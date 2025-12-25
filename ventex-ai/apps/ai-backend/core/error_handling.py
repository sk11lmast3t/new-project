"""
Error Handling and Diagnostics Module - Professional error handling and logging.

This module:
- Implements error boundaries
- Provides user-friendly error dialogs
- Maintains local log files
- Supports developer debug mode
- Never shows raw stack traces to users
"""

import logging
import logging.handlers
import traceback
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class ErrorBoundary:
    """Catches and handles errors gracefully."""
    
    def __init__(self, context: str = "Application"):
        """
        Initialize error boundary.
        
        Args:
            context: Context name for error reporting
        """
        self.context = context
        self.last_error: Optional[Exception] = None
        self.error_count = 0
    
    def handle_error(self, error: Exception, user_message: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle error gracefully.
        
        Args:
            error: Exception to handle
            user_message: Optional user-friendly message
        
        Returns:
            Error info dictionary
        """
        self.last_error = error
        self.error_count += 1
        
        # Log full error for debugging
        logger.error(
            f"Error in {self.context}",
            exc_info=True,
        )
        
        # Generate user-friendly message
        if user_message is None:
            user_message = self._generate_user_message(error)
        
        # Generate error info
        error_info = {
            'context': self.context,
            'error_type': type(error).__name__,
            'user_message': user_message,
            'timestamp': datetime.now().isoformat(),
            'error_count': self.error_count,
        }
        
        return error_info
    
    def _generate_user_message(self, error: Exception) -> str:
        """Generate user-friendly error message."""
        error_type = type(error).__name__
        
        # Map common errors to user-friendly messages
        messages = {
            'FileNotFoundError': 'File not found. Please check the file path and try again.',
            'PermissionError': 'Permission denied. Please check file permissions.',
            'MemoryError': 'Out of memory. Please close other applications and try again.',
            'TimeoutError': 'Operation timed out. Please try again.',
            'ConnectionError': 'Connection failed. Please check your network.',
            'ValueError': 'Invalid input. Please check your parameters.',
            'TypeError': 'Type error. Please check your input types.',
            'RuntimeError': 'Runtime error. Please try again or restart the application.',
        }
        
        return messages.get(error_type, f"An error occurred: {str(error)}")


class DiagnosticsCollector:
    """Collects diagnostic information for troubleshooting."""
    
    def __init__(self, app_data_dir: Path):
        """
        Initialize diagnostics collector.
        
        Args:
            app_data_dir: Application data directory
        """
        self.app_data_dir = app_data_dir
        self.diagnostics_dir = app_data_dir / 'diagnostics'
        self.diagnostics_dir.mkdir(parents=True, exist_ok=True)
    
    def collect(self) -> Dict[str, Any]:
        """
        Collect diagnostic information.
        
        Returns:
            Dictionary with diagnostic data
        """
        diagnostics = {
            'timestamp': datetime.now().isoformat(),
            'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            'platform': sys.platform,
            'environment': self._collect_environment(),
            'system': self._collect_system_info(),
            'gpu': self._collect_gpu_info(),
            'logs': self._collect_recent_logs(),
        }
        
        return diagnostics
    
    def _collect_environment(self) -> Dict[str, str]:
        """Collect environment variables (safe subset)."""
        safe_vars = {
            'PATH': os.environ.get('PATH', ''),
            'PYTHONPATH': os.environ.get('PYTHONPATH', ''),
            'CUDA_VISIBLE_DEVICES': os.environ.get('CUDA_VISIBLE_DEVICES', ''),
            'CUDA_HOME': os.environ.get('CUDA_HOME', ''),
        }
        return safe_vars
    
    def _collect_system_info(self) -> Dict[str, Any]:
        """Collect system information."""
        try:
            import platform
            import psutil
            
            return {
                'os': platform.system(),
                'os_version': platform.release(),
                'cpu_count': psutil.cpu_count(),
                'total_memory_gb': psutil.virtual_memory().total / (1024 ** 3),
                'available_memory_gb': psutil.virtual_memory().available / (1024 ** 3),
            }
        except Exception as e:
            logger.debug(f"Error collecting system info: {e}")
            return {}
    
    def _collect_gpu_info(self) -> Dict[str, Any]:
        """Collect GPU information."""
        try:
            import torch
            
            if torch.cuda.is_available():
                return {
                    'cuda_available': True,
                    'device_count': torch.cuda.device_count(),
                    'device_name': torch.cuda.get_device_name(0),
                    'cuda_version': torch.version.cuda,
                }
            else:
                return {'cuda_available': False}
        except Exception as e:
            logger.debug(f"Error collecting GPU info: {e}")
            return {}
    
    def _collect_recent_logs(self) -> list:
        """Collect recent log entries."""
        logs_dir = self.app_data_dir / 'logs'
        recent_logs = []
        
        if logs_dir.exists():
            log_files = sorted(logs_dir.glob('*.log'), key=lambda p: p.stat().st_mtime, reverse=True)
            
            for log_file in log_files[:3]:  # Last 3 log files
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()[-50:]  # Last 50 lines
                        recent_logs.append({
                            'file': log_file.name,
                            'lines': lines,
                        })
                except Exception as e:
                    logger.debug(f"Error reading log file {log_file}: {e}")
        
        return recent_logs
    
    def save_diagnostics(self) -> Path:
        """
        Save diagnostics to file.
        
        Returns:
            Path to diagnostics file
        """
        diagnostics = self.collect()
        
        filename = f"diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.diagnostics_dir / filename
        
        try:
            with open(filepath, 'w') as f:
                json.dump(diagnostics, f, indent=2, default=str)
            logger.info(f"Diagnostics saved to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Failed to save diagnostics: {e}")
            raise


class LoggingSetup:
    """Sets up application logging."""
    
    @staticmethod
    def setup_file_logging(log_dir: Path, debug: bool = False) -> None:
        """
        Setup file logging.
        
        Args:
            log_dir: Directory for log files
            debug: Enable debug logging
        """
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create rotating file handler
        log_file = log_dir / f"ventex_{datetime.now().strftime('%Y%m%d')}.log"
        
        handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
        )
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
        )
        handler.setFormatter(formatter)
        
        # Add to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        
        # Set level
        if debug:
            root_logger.setLevel(logging.DEBUG)
            handler.setLevel(logging.DEBUG)
        else:
            root_logger.setLevel(logging.INFO)
            handler.setLevel(logging.INFO)
        
        logger.info(f"File logging initialized: {log_file}")
    
    @staticmethod
    def setup_console_logging(debug: bool = False) -> None:
        """
        Setup console logging.
        
        Args:
            debug: Enable debug logging
        """
        handler = logging.StreamHandler(sys.stdout)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S',
        )
        handler.setFormatter(formatter)
        
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        
        if debug:
            root_logger.setLevel(logging.DEBUG)
            handler.setLevel(logging.DEBUG)
        else:
            root_logger.setLevel(logging.INFO)
            handler.setLevel(logging.INFO)


# Import os for environment collection
import os
