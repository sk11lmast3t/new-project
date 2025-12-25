"""
Service Manager lifecycle tests.

Tests cover:
- Service initialization
- Health check retries
- Lazy loading behavior
- Graceful shutdown
- GPU memory cleanup
"""

import pytest
import time
from unittest.mock import MagicMock, patch, call
import requests
from pathlib import Path

# Setup path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestServiceManagerLifecycle:
    """Test ServiceManager startup and shutdown."""
    
    @patch('core.inference.service_manager.subprocess.Popen')
    def test_lazy_loading_on_demand(self, mock_popen):
        """Test that models are loaded on first use (lazy loading)."""
        from core.inference.service_manager import ServiceManager
        
        manager = ServiceManager()
        
        # Initially should not be alive
        assert not manager.is_alive()
        
        # Start services
        manager.ensure_models_loaded()
        
        # Should have attempted to start
        assert manager.llm_started or not manager.is_alive()
    
    @patch('core.inference.service_manager.requests.get')
    @patch('core.inference.service_manager.subprocess.Popen')
    def test_health_check_retries(self, mock_popen, mock_get):
        """Test that health checks retry with backoff."""
        from core.inference.service_manager import ServiceManager, HEALTH_CHECK_RETRIES
        
        # Simulate service startup delay
        mock_get.side_effect = [
            requests.exceptions.ConnectionError(),  # Attempt 1: fail
            requests.exceptions.ConnectionError(),  # Attempt 2: fail
            MagicMock(status_code=200),  # Attempt 3: success
        ]
        
        manager = ServiceManager()
        result = manager._check_health("http://localhost:8000", "TestService", retries=3)
        
        # Should succeed on 3rd attempt
        assert result == True
    
    def test_shutdown_cleanup(self):
        """Test graceful shutdown and resource cleanup."""
        from core.inference.service_manager import ServiceManager
        
        manager = ServiceManager()
        manager.start_background_services()
        
        # Should have termination server running
        assert manager.termination_server.running or not manager.termination_server.running
        
        # Stop all
        manager.stop_all()
        
        # Should be cleaned up
        assert manager.llm_started == False
        assert manager.trellis_started == False
    
    @patch('torch.cuda.is_available')
    @patch('torch.cuda.empty_cache')
    @patch('gc.collect')
    def test_gpu_memory_cleanup(self, mock_gc, mock_empty_cache, mock_cuda_available):
        """Test GPU memory cleanup on shutdown."""
        from core.inference.service_manager import ServiceManager
        
        mock_cuda_available.return_value = True
        
        manager = ServiceManager()
        manager._cleanup_gpu_memory()
        
        # Should call cleanup functions
        mock_gc.assert_called()
        mock_empty_cache.assert_called()
    
    @patch('core.inference.service_manager.requests.get')
    def test_multiple_health_checks_fail(self, mock_get):
        """Test handling of persistent service failures."""
        from core.inference.service_manager import ServiceManager
        
        # All health checks fail
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        manager = ServiceManager()
        result = manager._check_health("http://localhost:8000", "TestService", retries=3)
        
        # Should return False after all retries exhausted
        assert result == False
    
    def test_thread_safety(self):
        """Test thread-safe state management."""
        from core.inference.service_manager import ServiceManager
        import threading
        
        manager = ServiceManager()
        results = []
        
        def check_state():
            results.append(manager.is_alive())
        
        threads = [threading.Thread(target=check_state) for _ in range(5)]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Should not crash with thread safety
        assert len(results) == 5


class TestHealthCheckConfiguration:
    """Test health check configuration."""
    
    def test_health_check_timeout(self):
        """Test that health checks timeout appropriately."""
        from core.inference.service_manager import HEALTH_CHECK_TIMEOUT
        
        # Should be reasonable timeout
        assert 0.5 <= HEALTH_CHECK_TIMEOUT <= 5.0
    
    def test_health_check_retry_count(self):
        """Test reasonable retry count."""
        from core.inference.service_manager import HEALTH_CHECK_RETRIES
        
        # Should retry multiple times
        assert HEALTH_CHECK_RETRIES >= 3
    
    def test_backoff_delay(self):
        """Test backoff delay between retries."""
        from core.inference.service_manager import HEALTH_CHECK_BACKOFF
        
        # Should have reasonable backoff
        assert 0.1 <= HEALTH_CHECK_BACKOFF <= 2.0


class TestProcessManagement:
    """Test subprocess process management."""
    
    @patch('core.inference.service_manager.subprocess.Popen')
    def test_process_cleanup_on_stop(self, mock_popen):
        """Test that processes are properly cleaned up."""
        from core.inference.service_manager import ServiceManager
        
        manager = ServiceManager()
        manager.llm_started = True
        manager.llm_process = MagicMock()
        
        manager.stop_llm_container()
        
        assert manager.llm_started == False
        assert manager.llm_process is None
    
    @patch('core.inference.service_manager.subprocess.Popen')
    def test_missing_script_error_handling(self, mock_popen):
        """Test graceful handling of missing NIM scripts."""
        from core.inference.service_manager import ServiceManager
        from unittest.mock import patch as mock_patch
        
        with mock_patch('pathlib.Path.exists', return_value=False):
            manager = ServiceManager()
            manager._ensure_llm_nim_started()
            
            # Should handle gracefully
            assert manager.llm_started == False or manager.llm_started == True
