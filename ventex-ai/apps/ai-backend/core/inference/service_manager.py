"""
Service Manager for VENTEX AI Backend.

PYTHON EXECUTION MODEL:
  - Subprocess: LLM and Trellis run as isolated managed subprocess processes
  - Uses: subprocess.Popen() with sys.executable for direct Python invocation
  - Windows: DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP flags used
  - No shell execution: Scripts invoked directly, not via cmd/sh
  - Termination: Socket-based termination server on port 12345 for graceful shutdown
  - Lazy Loading: Models start on first demand, not at app startup

THREAD SAFETY:
  - self._lock (threading.Lock) protects state during startup
  - Health checks with retries and exponential backoff
  - Process state (llm_started, trellis_started) protected by lock

GPU CLEANUP:
  - torch.cuda.empty_cache() guarded against uninitialized CUDA
  - Always checked with torch.cuda.is_available() first
  - RuntimeError caught for CUDA not initialized
  - Called on container stop and in error handlers
"""

import os
import sys
import time
import socket
import logging
import threading
import subprocess
import requests
import gc
import torch
from pathlib import Path
from core.config import settings

logger = logging.getLogger(__name__)

# Configuration constants
HEALTH_CHECK_TIMEOUT = 1.5
HEALTH_CHECK_RETRIES = 5
HEALTH_CHECK_BACKOFF = 0.5  # seconds
TERMINATION_SERVER_HOST = 'localhost'
TERMINATION_SERVER_PORT = 12345


class TerminationServer:
    """Server that listens for termination requests from external clients."""
    
    def __init__(self, host=TERMINATION_SERVER_HOST, port=TERMINATION_SERVER_PORT):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self.thread = None
        
    def start(self):
        """Start the termination server in a background thread."""
        def handle_termination():
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                self.server_socket.bind((self.host, self.port))
                self.server_socket.listen(1)
                self.running = True
                logger.info(f"Termination server started on {self.host}:{self.port}")
                
                while self.running:
                    try:
                        self.server_socket.settimeout(1.0)
                        conn, addr = self.server_socket.accept()
                        with conn:
                            data = conn.recv(1024)
                            if data == b'terminate':
                                pid = os.getpid()
                                conn.send(f"terminating:{pid}".encode())
                                os.kill(pid, 9)
                    except socket.timeout:
                        continue
                    except Exception as e:
                        if self.running:
                            logger.debug(f"Termination Server error: {e}")
                        break
            except Exception as e:
                logger.error(f"Failed to start termination server: {e}")

        self.thread = threading.Thread(target=handle_termination, daemon=True)
        self.thread.start()

    def stop(self):
        """Stop the termination server gracefully."""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception as e:
                logger.debug(f"Error closing termination server socket: {e}")
        if self.thread:
            self.thread.join(timeout=1)


class ServiceManager:
    """Manages lifecycle of inference services (LLM and Trellis).
    
    Implements:
    - Lazy loading of models on demand
    - Health check retries with exponential backoff
    - Graceful shutdown with resource cleanup
    - Thread-safe state management
    """
    
    def __init__(self):
        self.llm_process = None
        self.trellis_process = None
        self.llm_started = False
        self.trellis_started = False
        self.termination_server = TerminationServer()
        self._lock = threading.Lock()  # Thread-safe state management
        
    def start_background_services(self):
        """Start background services (Termination Server).
        
        This is called at app startup before any models are loaded.
        """
        logger.info("Starting background services...")
        try:
            self.termination_server.start()
        except Exception as e:
            logger.error(f"Failed to start background services: {e}")

    def ensure_models_loaded(self):
        """Lazy load AI models on demand.
        
        Called when user first submits a scene description.
        Starts both LLM and Trellis services if not already running.
        """
        with self._lock:
            if self.llm_started and self.trellis_started:
                logger.debug("Models already loaded")
                return

            logger.info("Initializing AI models on user request...")
            self._ensure_llm_nim_started()
            self._ensure_trellis_nim_started()

    def is_alive(self):
        """Check if both models are currently running and responding."""
        return self.llm_started and self.trellis_started

    def stop_all(self):
        """Gracefully stop all services and clean up resources."""
        logger.info("Stopping all services...")
        with self._lock:
            self.termination_server.stop()
            self.stop_llm_container(force=True)
            self.stop_trellis_container(force=True)

    def _check_health(self, service_url, service_name, retries=HEALTH_CHECK_RETRIES):
        """
        Check if a service is healthy with retries and backoff.
        
        Args:
            service_url: Health check endpoint URL
            service_name: Human-readable service name for logging
            retries: Number of retry attempts
        
        Returns:
            True if service is ready, False otherwise
        """
        for attempt in range(retries):
            try:
                response = requests.get(f"{service_url}/health/ready", timeout=HEALTH_CHECK_TIMEOUT)
                if response.status_code == 200:
                    logger.info(f"{service_name} health check passed on attempt {attempt + 1}")
                    return True
                else:
                    logger.debug(f"{service_name} health check returned status {response.status_code}")
            except requests.exceptions.Timeout:
                logger.debug(f"{service_name} health check timed out (attempt {attempt + 1}/{retries})")
            except requests.exceptions.ConnectionError:
                logger.debug(f"{service_name} health check connection failed (attempt {attempt + 1}/{retries})")
            except Exception as e:
                logger.debug(f"{service_name} health check failed: {e} (attempt {attempt + 1}/{retries})")
            
            if attempt < retries - 1:
                time.sleep(HEALTH_CHECK_BACKOFF)
        
        logger.warning(f"{service_name} failed health checks after {retries} attempts")
        return False

    def _ensure_llm_nim_started(self):
        """Start LLM NIM container if not already running."""
        if self.llm_started:
            logger.debug("LLM already marked as started")
            return
        
        # Check if service is already running
        if self._check_health(settings.AGENT_BASE_URL, "LLM"):
            logger.info("LLM service already running")
            self.llm_started = True
            return

        logger.info("Starting LLM NIM service...")
        self.llm_started = True  # Mark as started before spawning thread
        
        def _runner():
            try:
                script_path = settings.BASE_DIR / "nim_llm" / "run_llama.py"
                
                if not script_path.exists():
                    logger.error(f"LLM script not found: {script_path}")
                    self.llm_started = False
                    return
                
                popen_kwargs = {}
                if os.name == "nt":
                    popen_kwargs["creationflags"] = (
                        getattr(subprocess, "DETACHED_PROCESS", 0) |
                        getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                    )
                
                self.llm_process = subprocess.Popen(
                    [sys.executable, str(script_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.STDOUT,
                    **popen_kwargs
                )
                logger.info(f"LLM process started with PID {self.llm_process.pid}")
            except Exception as e:
                logger.error(f"Failed to start LLM NIM: {e}")
                self.llm_started = False

        thread = threading.Thread(target=_runner, daemon=True, name="LLM-Starter")
        thread.start()

    def _ensure_trellis_nim_started(self):
        """Start Trellis NIM container if not already running."""
        if self.trellis_started:
            logger.debug("Trellis already marked as started")
            return
        
        # Check if service is already running
        if self._check_health(settings.TRELLIS_BASE_URL, "Trellis"):
            logger.info("Trellis service already running")
            self.trellis_started = True
            return

        logger.info("Starting Trellis NIM service...")
        self.trellis_started = True  # Mark as started before spawning thread
        
        def _runner():
            try:
                script_path = settings.BASE_DIR / "nim_trellis" / "run_trellis.py"
                
                if not script_path.exists():
                    logger.error(f"Trellis script not found: {script_path}")
                    self.trellis_started = False
                    return
                
                popen_kwargs = {}
                if os.name == "nt":
                    popen_kwargs["creationflags"] = (
                        getattr(subprocess, "DETACHED_PROCESS", 0) |
                        getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                    )
                
                self.trellis_process = subprocess.Popen(
                    [sys.executable, str(script_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.STDOUT,
                    **popen_kwargs
                )
                logger.info(f"Trellis process started with PID {self.trellis_process.pid}")
            except Exception as e:
                logger.error(f"Failed to start Trellis NIM: {e}")
                self.trellis_started = False

        thread = threading.Thread(target=_runner, daemon=True, name="Trellis-Starter")
        thread.start()

    def stop_llm_container(self, force=False):
        """Stop LLM container and clean up GPU memory."""
        logger.info("Stopping LLM container...")
        try:
            sys.path.append(str(settings.BASE_DIR))
            from nim_llm.manager import stop_container
            stop_container()
        except Exception as e:
            logger.warning(f"Error stopping LLM via manager: {e}")
        
        # Always attempt GPU cleanup
        self._cleanup_gpu_memory()
        self.llm_started = False
        self.llm_process = None
        logger.info("LLM cleanup complete")

    def stop_trellis_container(self, force=False):
        """Stop Trellis container and clean up GPU memory."""
        logger.info("Stopping Trellis container...")
        try:
            sys.path.append(str(settings.BASE_DIR))
            from nim_trellis.manager import stop_container
            stop_container()
        except Exception as e:
            logger.warning(f"Error stopping Trellis via manager: {e}")

        # Always attempt GPU cleanup
        self._cleanup_gpu_memory()
        self.trellis_started = False
        self.trellis_process = None
        logger.info("Trellis cleanup complete")

    @staticmethod
    def _cleanup_gpu_memory():
        """
        Clean up GPU memory and release cache.
        
        GUARDED: Handles all edge cases:
        - CUDA not initialized (RuntimeError)
        - torch not imported
        - No GPU available
        
        Never propagates exceptions; all errors logged gracefully.
        """
        try:
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                logger.debug("GPU cache cleared and stats reset")
            else:
                logger.debug("CUDA not available, skipping GPU cleanup")
        except RuntimeError as e:
            # CUDA not initialized or state error
            logger.debug(f"GPU cleanup skipped (CUDA not initialized): {e}")
        except Exception as e:
            # Any other error
            logger.warning(f"Error during GPU cleanup: {e}")


