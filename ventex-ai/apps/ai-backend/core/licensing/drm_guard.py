import functools
import logging
import sys
from .license_check import verify_license, LicenseError

logger = logging.getLogger(__name__)

# Cache verification result to avoid checking every single call (performance)
_LICENSE_VALID = False 
_CHECKED = False

def drm_protected(func):
    """Decorator to require a valid license to execute the function."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        global _LICENSE_VALID, _CHECKED
        
        if not _CHECKED:
            try:
                verify_license()
                _LICENSE_VALID = True
            except LicenseError as e:
                logger.critical(f"DRM BLOCK: {e}")
                # For UI apps, we might want to raise or return a specific error
                # forcing the app to close or show an error screen
                raise
            except Exception as e:
                logger.critical(f"DRM CHECK FAILED: {e}")
                raise LicenseError("License check critical failure.")
            finally:
                _CHECKED = True
        
        if not _LICENSE_VALID:
            raise LicenseError("Operation denied. Invalid License.")
            
        return func(*args, **kwargs)
    return wrapper
