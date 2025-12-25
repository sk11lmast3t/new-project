"""
Path Safety Module - OS-safe path handling for Windows and Unix.

This module:
- Resolves paths safely at runtime
- Handles relative path failures post-install
- Uses OS-safe temp directories
- Validates paths before read/write
"""

import logging
import os
import sys
import tempfile
from pathlib import Path
from typing import Optional, Union
import platform

logger = logging.getLogger(__name__)


class PathResolver:
    """Resolves application paths safely."""
    
    def __init__(self):
        """Initialize path resolver."""
        self._app_root: Optional[Path] = None
        self._app_data_dir: Optional[Path] = None
        self._cache_dir: Optional[Path] = None
        self._temp_dir: Optional[Path] = None
    
    def set_app_root(self, path: Union[str, Path]) -> None:
        """
        Set application root directory.
        
        Args:
            path: Application root path
        """
        self._app_root = Path(path).resolve()
        logger.info(f"App root: {self._app_root}")
    
    def set_app_data_dir(self, path: Union[str, Path]) -> None:
        """
        Set application data directory.
        
        Args:
            path: Application data directory
        """
        self._app_data_dir = Path(path).resolve()
        self._app_data_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"App data dir: {self._app_data_dir}")
    
    def get_app_root(self) -> Path:
        """Get application root directory."""
        if self._app_root is None:
            # Fallback: use script directory
            self._app_root = Path(__file__).parent.parent.parent.resolve()
        return self._app_root
    
    def get_app_data_dir(self) -> Path:
        """Get application data directory."""
        if self._app_data_dir is None:
            # Fallback: use OS-specific app data directory
            if sys.platform == 'win32':
                # Windows: %APPDATA%/Ventex
                app_data = Path(os.environ.get('APPDATA', os.path.expanduser('~')))
                self._app_data_dir = app_data / 'Ventex'
            else:
                # Unix: ~/.ventex
                self._app_data_dir = Path.home() / '.ventex'
            
            self._app_data_dir.mkdir(parents=True, exist_ok=True)
        
        return self._app_data_dir
    
    def get_cache_dir(self) -> Path:
        """Get cache directory."""
        if self._cache_dir is None:
            self._cache_dir = self.get_app_data_dir() / 'cache'
            self._cache_dir.mkdir(parents=True, exist_ok=True)
        return self._cache_dir
    
    def get_temp_dir(self) -> Path:
        """Get temporary directory."""
        if self._temp_dir is None:
            # Use OS temp directory
            base_temp = Path(tempfile.gettempdir())
            self._temp_dir = base_temp / 'ventex-ai'
            self._temp_dir.mkdir(parents=True, exist_ok=True)
        return self._temp_dir
    
    def get_models_dir(self) -> Path:
        """Get models directory."""
        models_dir = self.get_app_data_dir() / 'models'
        models_dir.mkdir(parents=True, exist_ok=True)
        return models_dir
    
    def get_projects_dir(self) -> Path:
        """Get projects directory."""
        projects_dir = self.get_app_data_dir() / 'projects'
        projects_dir.mkdir(parents=True, exist_ok=True)
        return projects_dir
    
    def get_logs_dir(self) -> Path:
        """Get logs directory."""
        logs_dir = self.get_app_data_dir() / 'logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        return logs_dir
    
    def resolve_path(self, path: Union[str, Path]) -> Path:
        """
        Resolve path safely.
        
        Args:
            path: Path to resolve
        
        Returns:
            Resolved absolute path
        
        Raises:
            ValueError: If path is invalid
        """
        try:
            resolved = Path(path).resolve()
            
            # Validate path doesn't escape app boundaries
            if not self._is_safe_path(resolved):
                raise ValueError(f"Path escapes app boundaries: {path}")
            
            return resolved
        except Exception as e:
            logger.error(f"Failed to resolve path {path}: {e}")
            raise
    
    def _is_safe_path(self, path: Path) -> bool:
        """
        Check if path is safe (doesn't escape app boundaries).
        
        Args:
            path: Path to check
        
        Returns:
            True if safe
        """
        # Allow paths within app data directory
        try:
            path.relative_to(self.get_app_data_dir())
            return True
        except ValueError:
            pass
        
        # Allow paths within temp directory
        try:
            path.relative_to(self.get_temp_dir())
            return True
        except ValueError:
            pass
        
        # Allow paths within app root (for development)
        try:
            path.relative_to(self.get_app_root())
            return True
        except ValueError:
            pass
        
        # Allow user home directory (for projects)
        try:
            path.relative_to(Path.home())
            return True
        except ValueError:
            pass
        
        return False
    
    def validate_read_path(self, path: Union[str, Path]) -> bool:
        """
        Validate path for reading.
        
        Args:
            path: Path to validate
        
        Returns:
            True if valid and readable
        """
        try:
            resolved = self.resolve_path(path)
            if not resolved.exists():
                logger.error(f"Path does not exist: {path}")
                return False
            if not os.access(resolved, os.R_OK):
                logger.error(f"Path is not readable: {path}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to validate read path {path}: {e}")
            return False
    
    def validate_write_path(self, path: Union[str, Path]) -> bool:
        """
        Validate path for writing.
        
        Args:
            path: Path to validate
        
        Returns:
            True if valid and writable
        """
        try:
            resolved = self.resolve_path(path)
            
            # Check parent directory exists and is writable
            parent = resolved.parent
            if not parent.exists():
                parent.mkdir(parents=True, exist_ok=True)
            
            if not os.access(parent, os.W_OK):
                logger.error(f"Parent directory is not writable: {parent}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"Failed to validate write path {path}: {e}")
            return False


# Global path resolver instance
_path_resolver: Optional[PathResolver] = None


def get_path_resolver() -> PathResolver:
    """Get global path resolver instance."""
    global _path_resolver
    if _path_resolver is None:
        _path_resolver = PathResolver()
    return _path_resolver


def initialize_paths(app_root: Union[str, Path], app_data_dir: Union[str, Path]) -> None:
    """
    Initialize path resolver.
    
    Args:
        app_root: Application root directory
        app_data_dir: Application data directory
    """
    resolver = get_path_resolver()
    resolver.set_app_root(app_root)
    resolver.set_app_data_dir(app_data_dir)
    logger.info("Path resolver initialized")
