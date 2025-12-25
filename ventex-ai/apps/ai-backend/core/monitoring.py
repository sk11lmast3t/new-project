"""
GPU memory monitoring and resource management.
"""

import torch
import threading
import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class GPUMonitor:
    """Monitor GPU memory usage and warn when usage is high."""
    
    def __init__(self, warning_threshold_gb: float = 14.4):
        """
        Initialize GPU monitor.
        
        Args:
            warning_threshold_gb: VRAM usage threshold in GB to trigger warning (default 14.4 = 90% of 16GB)
        """
        self.monitoring = False
        self.thread: Optional[threading.Thread] = None
        self.warning_threshold_gb = warning_threshold_gb
        self.last_warning_time = 0
        self.warning_interval = 300  # Only warn once every 5 minutes
    
    def start(self):
        """Start monitoring GPU memory in background thread."""
        if self.monitoring:
            logger.warning("GPU monitor already running")
            return
        
        self.monitoring = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True, name="GPUMonitor")
        self.thread.start()
        logger.info("GPU memory monitor started")
    
    def stop(self):
        """Stop monitoring GPU memory."""
        self.monitoring = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("GPU memory monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop."""
        while self.monitoring:
            try:
                if torch.cuda.is_available():
                    allocated_gb = torch.cuda.memory_allocated() / (1024 ** 3)
                    reserved_gb = torch.cuda.memory_reserved() / (1024 ** 3)
                    max_allocated_gb = torch.cuda.max_memory_allocated() / (1024 ** 3)
                    
                    # Log memory usage periodically
                    logger.debug(
                        f"GPU Memory - Allocated: {allocated_gb:.2f}GB, "
                        f"Reserved: {reserved_gb:.2f}GB, "
                        f"Max Allocated: {max_allocated_gb:.2f}GB"
                    )
                    
                    # Warn if usage exceeds threshold (but throttle warnings)
                    current_time = time.time()
                    if (allocated_gb > self.warning_threshold_gb and 
                        current_time - self.last_warning_time > self.warning_interval):
                        logger.warning(
                            f"GPU memory usage high: {allocated_gb:.2f}GB allocated "
                            f"(threshold: {self.warning_threshold_gb:.2f}GB). "
                            "Consider cleaning up GPU memory."
                        )
                        self.last_warning_time = current_time
                
            except Exception as e:
                logger.error(f"Error in GPU monitoring loop: {e}")
            
            # Check every 30 seconds
            time.sleep(30)
    
    def get_memory_info(self) -> dict:
        """Get current GPU memory information."""
        if not torch.cuda.is_available():
            return {
                "available": False,
                "allocated_gb": 0,
                "reserved_gb": 0,
                "max_allocated_gb": 0,
            }
        
        return {
            "available": True,
            "allocated_gb": torch.cuda.memory_allocated() / (1024 ** 3),
            "reserved_gb": torch.cuda.memory_reserved() / (1024 ** 3),
            "max_allocated_gb": torch.cuda.max_memory_allocated() / (1024 ** 3),
        }
    
    def cleanup_memory(self):
        """Force cleanup of GPU memory cache."""
        try:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                logger.info("GPU memory cache cleared")
        except Exception as e:
            logger.error(f"Error cleaning up GPU memory: {e}")

# Global monitor instance
_global_monitor: Optional[GPUMonitor] = None

def get_monitor() -> GPUMonitor:
    """Get or create global GPU monitor instance."""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = GPUMonitor()
    return _global_monitor




