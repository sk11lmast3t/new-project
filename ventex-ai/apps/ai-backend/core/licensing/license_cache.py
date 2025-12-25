"""
License cache for offline grace period support.

Stores the last successful license validation timestamp to allow
offline operation for a grace period after last online check.
"""

import json
import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Grace period: 30 days offline operation after last successful validation
GRACE_PERIOD_DAYS = 30
CACHE_FILE = Path.home() / ".ventex" / "license_cache.json"


class LicenseCache:
    """Manages cached license validation for offline grace period."""
    
    def __init__(self, cache_file: Optional[Path] = None):
        self.cache_file = cache_file or CACHE_FILE
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
    
    def get_cached_validation(self) -> Optional[Dict[str, Any]]:
        """Get cached license validation if it exists and is valid."""
        if not self.cache_file.exists():
            return None
        
        try:
            with open(self.cache_file, 'r') as f:
                cache_data = json.load(f)
            
            # Check if cache is still within grace period
            cached_time = cache_data.get('validated_at', 0)
            grace_until = cached_time + (GRACE_PERIOD_DAYS * 86400)
            current_time = time.time()
            
            if current_time < grace_until:
                logger.info(f"Using cached license validation (grace until {datetime.fromtimestamp(grace_until)})")
                return cache_data
            else:
                logger.warning("Cached license validation expired (grace period exceeded)")
                return None
                
        except Exception as e:
            logger.error(f"Error reading license cache: {e}")
            return None
    
    def cache_validation(self, license_data: Dict[str, Any]) -> None:
        """Cache successful license validation."""
        try:
            cache_data = {
                'validated_at': time.time(),
                'license_data': license_data,
                'grace_until': time.time() + (GRACE_PERIOD_DAYS * 86400),
            }
            
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            
            logger.info("License validation cached successfully")
            
        except Exception as e:
            logger.error(f"Error caching license validation: {e}")
    
    def clear_cache(self) -> None:
        """Clear the license cache."""
        try:
            if self.cache_file.exists():
                self.cache_file.unlink()
                logger.info("License cache cleared")
        except Exception as e:
            logger.error(f"Error clearing license cache: {e}")
    
    def is_online(self) -> bool:
        """Check if we have internet connectivity."""
        try:
            import socket
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False




