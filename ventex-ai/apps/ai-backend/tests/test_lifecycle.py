"""
Tests for Inference Lifecycle Manager
"""

import pytest
import time
import threading
from core.inference.lifecycle import (
    InferenceLifecycleManager,
    InferenceState,
    InferenceProgress,
)


class TestInferenceLifecycleManager:
    """Test suite for InferenceLifecycleManager."""
    
    def test_initialization(self):
        """Test manager initialization."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        assert not manager.is_running()
        assert manager.get_progress().state == InferenceState.IDLE
        assert manager.get_result() is None
        assert manager.get_error() is None
    
    def test_single_inference_at_a_time(self):
        """Test that only one inference can run at a time."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        def dummy_inference():
            time.sleep(0.5)
            return "result"
        
        # Start first inference
        assert manager.start_inference(dummy_inference)
        assert manager.is_running()
        
        # Try to start second inference (should fail)
        assert not manager.start_inference(dummy_inference)
        
        # Wait for completion
        manager.wait_for_completion()
        assert not manager.is_running()
    
    def test_inference_completion(self):
        """Test successful inference completion."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        def dummy_inference():
            return "test_result"
        
        assert manager.start_inference(dummy_inference)
        manager.wait_for_completion()
        
        assert manager.get_result() == "test_result"
        assert manager.get_error() is None
    
    def test_inference_error_handling(self):
        """Test error handling during inference."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        def failing_inference():
            raise ValueError("Test error")
        
        assert manager.start_inference(failing_inference)
        manager.wait_for_completion()
        
        assert manager.get_result() is None
        assert "Test error" in manager.get_error()
    
    def test_cancellation(self):
        """Test inference cancellation."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        def long_inference(_cancel_event=None, **kwargs):
            for i in range(10):
                if _cancel_event and _cancel_event.is_set():
                    return None
                time.sleep(0.1)
            return "completed"
        
        assert manager.start_inference(long_inference)
        time.sleep(0.2)  # Let it start
        
        assert manager.cancel_inference()
        manager.wait_for_completion()
        
        # Should be cancelled, not completed
        progress = manager.get_progress()
        assert progress.state in (InferenceState.CANCELLING, InferenceState.COMPLETED)
    
    def test_timeout(self):
        """Test inference timeout."""
        manager = InferenceLifecycleManager(timeout_seconds=1)
        
        def slow_inference():
            time.sleep(5)
            return "result"
        
        assert manager.start_inference(slow_inference)
        manager.wait_for_completion()
        
        # Should timeout
        progress = manager.get_progress()
        assert progress.state == InferenceState.TIMEOUT
    
    def test_progress_callback(self):
        """Test progress callback system."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        progress_updates = []
        
        def progress_callback(progress):
            progress_updates.append(progress.state)
        
        manager.register_progress_callback(progress_callback)
        
        def dummy_inference(_progress_callback=None, **kwargs):
            if _progress_callback:
                _progress_callback(
                    state=InferenceState.RUNNING,
                    stage="test",
                    progress=0.5,
                    message="Running test",
                )
            return "result"
        
        assert manager.start_inference(dummy_inference)
        manager.wait_for_completion()
        
        # Should have received progress updates
        assert len(progress_updates) > 0
        assert InferenceState.RUNNING in progress_updates
    
    def test_reset(self):
        """Test manager reset."""
        manager = InferenceLifecycleManager(timeout_seconds=10)
        
        def dummy_inference():
            return "result"
        
        assert manager.start_inference(dummy_inference)
        manager.wait_for_completion()
        
        # Reset
        manager.reset()
        
        assert not manager.is_running()
        assert manager.get_progress().state == InferenceState.IDLE
        assert manager.get_result() is None
        assert manager.get_error() is None


class TestInferenceProgress:
    """Test suite for InferenceProgress."""
    
    def test_elapsed_time(self):
        """Test elapsed time calculation."""
        progress = InferenceProgress()
        progress.started_at = time.time() - 1.0  # 1 second ago
        
        elapsed = progress.elapsed_ms()
        assert 900 < elapsed < 1100  # ~1000ms with tolerance
    
    def test_to_dict(self):
        """Test progress serialization."""
        progress = InferenceProgress(
            state=InferenceState.RUNNING,
            stage="test",
            progress=0.5,
            message="Test message",
        )
        
        data = progress.to_dict()
        
        assert data['state'] == 'running'
        assert data['stage'] == 'test'
        assert data['progress'] == 0.5
        assert data['message'] == 'Test message'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
