"""
Inference Lifecycle Manager - Hardened inference execution with lifecycle control.

This module implements:
- Single inference at a time (global lock)
- No automatic inference on UI state change
- Explicit user-triggered generation only
- Cancellation support
- Timeout watchdog
- Graceful failure recovery
"""

import asyncio
import logging
import threading
import time
from enum import Enum
from typing import Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class InferenceState(Enum):
    """Inference execution states."""
    IDLE = "idle"
    PREPARING = "preparing"
    LOADING_MODELS = "loading_models"
    RUNNING = "running"
    CANCELLING = "cancelling"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class InferenceProgress:
    """Inference progress tracking."""
    state: InferenceState = InferenceState.IDLE
    stage: str = ""
    progress: float = 0.0
    message: str = ""
    started_at: Optional[datetime] = None
    estimated_remaining_ms: int = 0
    
    def elapsed_ms(self) -> int:
        """Get elapsed time in milliseconds."""
        if self.started_at:
            return int((datetime.now() - self.started_at).total_seconds() * 1000)
        return 0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "state": self.state.value,
            "stage": self.stage,
            "progress": self.progress,
            "message": self.message,
            "elapsed_ms": self.elapsed_ms(),
            "estimated_remaining_ms": self.estimated_remaining_ms,
        }


class InferenceLifecycleManager:
    """
    Manages inference lifecycle with strict controls.
    
    Ensures:
    - Only one inference at a time
    - No automatic triggers
    - Explicit user control
    - Graceful cancellation
    - Timeout protection
    """
    
    def __init__(self, timeout_seconds: int = 600):
        """
        Initialize lifecycle manager.
        
        Args:
            timeout_seconds: Maximum inference duration before timeout
        """
        self.timeout_seconds = timeout_seconds
        self._lock = threading.RLock()
        self._inference_thread: Optional[threading.Thread] = None
        self._cancel_event = threading.Event()
        self._progress = InferenceProgress()
        self._progress_callbacks: list[Callable[[InferenceProgress], None]] = []
        self._result: Optional[Any] = None
        self._error: Optional[str] = None
        
    def is_running(self) -> bool:
        """Check if inference is currently running."""
        with self._lock:
            return self._progress.state in (
                InferenceState.PREPARING,
                InferenceState.LOADING_MODELS,
                InferenceState.RUNNING,
            )
    
    def get_progress(self) -> InferenceProgress:
        """Get current inference progress."""
        with self._lock:
            return InferenceProgress(
                state=self._progress.state,
                stage=self._progress.stage,
                progress=self._progress.progress,
                message=self._progress.message,
                started_at=self._progress.started_at,
                estimated_remaining_ms=self._progress.estimated_remaining_ms,
            )
    
    def register_progress_callback(self, callback: Callable[[InferenceProgress], None]) -> None:
        """Register callback for progress updates."""
        with self._lock:
            self._progress_callbacks.append(callback)
    
    def _emit_progress(self) -> None:
        """Emit progress to all registered callbacks."""
        progress = self.get_progress()
        for callback in self._progress_callbacks:
            try:
                callback(progress)
            except Exception as e:
                logger.error(f"Error in progress callback: {e}")
    
    def _update_progress(
        self,
        state: InferenceState,
        stage: str = "",
        progress: float = 0.0,
        message: str = "",
        estimated_remaining_ms: int = 0,
    ) -> None:
        """Update progress state and emit callbacks."""
        with self._lock:
            self._progress.state = state
            self._progress.stage = stage
            self._progress.progress = progress
            self._progress.message = message
            self._progress.estimated_remaining_ms = estimated_remaining_ms
            
            if self._progress.started_at is None and state != InferenceState.IDLE:
                self._progress.started_at = datetime.now()
        
        self._emit_progress()
    
    def start_inference(
        self,
        inference_fn: Callable[..., Any],
        *args,
        **kwargs
    ) -> bool:
        """
        Start inference execution.
        
        Args:
            inference_fn: Async or sync function to execute
            *args: Positional arguments for inference_fn
            **kwargs: Keyword arguments for inference_fn
        
        Returns:
            True if inference started, False if already running
        """
        with self._lock:
            if self.is_running():
                logger.warning("Inference already running, rejecting new request")
                return False
            
            # Reset state
            self._cancel_event.clear()
            self._result = None
            self._error = None
            self._progress = InferenceProgress()
            
            # Start inference thread
            self._inference_thread = threading.Thread(
                target=self._run_inference,
                args=(inference_fn, args, kwargs),
                daemon=False,
                name="InferenceWorker",
            )
            self._inference_thread.start()
            
            logger.info("Inference started")
            return True
    
    def _run_inference(
        self,
        inference_fn: Callable[..., Any],
        args: tuple,
        kwargs: dict,
    ) -> None:
        """
        Execute inference with timeout and cancellation support.
        
        Args:
            inference_fn: Function to execute
            args: Positional arguments
            kwargs: Keyword arguments
        """
        try:
            self._update_progress(
                InferenceState.PREPARING,
                stage="preparing",
                message="Preparing inference...",
            )
            
            # Add cancel event to kwargs for cancellation support
            kwargs['_cancel_event'] = self._cancel_event
            kwargs['_progress_callback'] = self._update_progress
            
            # Execute with timeout
            start_time = time.time()
            timeout_at = start_time + self.timeout_seconds
            
            # Check if function is async
            if asyncio.iscoroutinefunction(inference_fn):
                # Run async function
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    self._result = loop.run_until_complete(
                        asyncio.wait_for(
                            inference_fn(*args, **kwargs),
                            timeout=self.timeout_seconds,
                        )
                    )
                finally:
                    loop.close()
            else:
                # Run sync function
                self._result = inference_fn(*args, **kwargs)
            
            # Check if cancelled during execution
            if self._cancel_event.is_set():
                self._update_progress(
                    InferenceState.COMPLETED,
                    stage="cancelled",
                    message="Inference cancelled by user",
                )
                logger.info("Inference cancelled")
                return
            
            # Success
            elapsed_ms = int((time.time() - start_time) * 1000)
            self._update_progress(
                InferenceState.COMPLETED,
                stage="complete",
                progress=1.0,
                message=f"Inference completed in {elapsed_ms}ms",
            )
            logger.info(f"Inference completed in {elapsed_ms}ms")
            
        except asyncio.TimeoutError:
            self._error = f"Inference timeout after {self.timeout_seconds}s"
            self._update_progress(
                InferenceState.TIMEOUT,
                stage="timeout",
                message=self._error,
            )
            logger.error(self._error)
            
        except Exception as e:
            self._error = str(e)
            self._update_progress(
                InferenceState.FAILED,
                stage="error",
                message=f"Inference failed: {self._error}",
            )
            logger.error(f"Inference failed: {e}", exc_info=True)
    
    def cancel_inference(self) -> bool:
        """
        Request inference cancellation.
        
        Returns:
            True if cancellation requested, False if not running
        """
        with self._lock:
            if not self.is_running():
                logger.warning("No inference running to cancel")
                return False
            
            self._cancel_event.set()
            self._update_progress(
                InferenceState.CANCELLING,
                stage="cancelling",
                message="Cancelling inference...",
            )
            logger.info("Cancellation requested")
            return True
    
    def wait_for_completion(self, timeout_seconds: Optional[int] = None) -> bool:
        """
        Wait for inference to complete.
        
        Args:
            timeout_seconds: Maximum time to wait
        
        Returns:
            True if completed, False if timeout
        """
        if self._inference_thread:
            self._inference_thread.join(timeout=timeout_seconds)
            return not self._inference_thread.is_alive()
        return True
    
    def get_result(self) -> Optional[Any]:
        """Get inference result (blocks until complete)."""
        self.wait_for_completion()
        return self._result
    
    def get_error(self) -> Optional[str]:
        """Get inference error message."""
        return self._error
    
    def reset(self) -> None:
        """Reset to idle state."""
        with self._lock:
            if self.is_running():
                logger.warning("Cannot reset while inference is running")
                return
            
            self._progress = InferenceProgress()
            self._result = None
            self._error = None
            self._cancel_event.clear()
            logger.debug("Lifecycle manager reset")
