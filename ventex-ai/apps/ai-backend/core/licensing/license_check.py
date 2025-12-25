import json
import base64
import logging
import datetime
import os
from pathlib import Path
from typing import Optional, Dict, Any
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization
from .hardware_id import get_hardware_fingerprint
from .license_cache import LicenseCache, GRACE_PERIOD_DAYS

logger = logging.getLogger(__name__)

# License file paths - can be overridden via environment variables
# Default to user data directory or current directory
def _get_license_file_path() -> Path:
    """Get license file path with proper fallback."""
    if os.environ.get("VENTEX_LICENSE_FILE"):
        return Path(os.environ["VENTEX_LICENSE_FILE"])
    
    # Try user data directory first
    import platform
    if platform.system() == "Windows":
        user_data = Path(os.environ.get("APPDATA", Path.home())) / "Ventex"
    else:
        user_data = Path.home() / ".ventex"
    user_data.mkdir(parents=True, exist_ok=True)
    
    user_license = user_data / "license.json"
    if user_license.exists():
        return user_license
    
    # Fallback to current directory (development)
    return Path("license.json")

def _get_public_key_file_path() -> Path:
    """Get public key file path with proper fallback."""
    if os.environ.get("VENTEX_PUBLIC_KEY_FILE"):
        return Path(os.environ["VENTEX_PUBLIC_KEY_FILE"])
    
    # Try user data directory first
    import platform
    if platform.system() == "Windows":
        user_data = Path(os.environ.get("APPDATA", Path.home())) / "Ventex"
    else:
        user_data = Path.home() / ".ventex"
    user_data.mkdir(parents=True, exist_ok=True)
    
    user_key = user_data / "public.pem"
    if user_key.exists():
        return user_key
    
    # Fallback to current directory (development)
    return Path("public.pem")

LICENSE_FILE = _get_license_file_path()
PUBLIC_KEY_FILE = _get_public_key_file_path()

class LicenseError(Exception):
    pass

class LicenseStatus:
    """License validation status with offline support."""
    def __init__(self, valid: bool, offline: bool = False, grace_until: Optional[datetime.datetime] = None, error: Optional[str] = None):
        self.valid = valid
        self.offline = offline
        self.grace_until = grace_until
        self.error = error

def verify_license_online() -> LicenseStatus:
    """
    Verify the license file with full online validation.
    Returns LicenseStatus with validation result.
    
    Security Note: License check is FAIL-CLOSED. Both license.json and public.pem
    must exist and be valid. For testing only, use DISABLE_LICENSE_CHECK=1 env var.
    """
    # Allow explicit test bypass only with environment variable
    if os.environ.get("DISABLE_LICENSE_CHECK") == "1":
        logger.warning("LICENSE CHECK DISABLED (env var DISABLE_LICENSE_CHECK=1) - TEST MODE ONLY")
        return LicenseStatus(valid=True)
    
    if not LICENSE_FILE.exists():
        return LicenseStatus(valid=False, error="License file not found. Required file: license.json")

    if not PUBLIC_KEY_FILE.exists():
        return LicenseStatus(
            valid=False,
            error="Public key not found. Required file: public.pem. Ensure public.pem is bundled with the application."
        )

    try:
        with open(LICENSE_FILE, "r") as f:
            license_data = json.load(f)
        
        signature = base64.b64decode(license_data.pop("signature"))
        payload = json.dumps(license_data, sort_keys=True).encode()
        
        with open(PUBLIC_KEY_FILE, "rb") as f:
            public_key = serialization.load_pem_public_key(f.read())

        public_key.verify(
            signature,
            payload,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        # Check Hardware ID
        current_hw_id = get_hardware_fingerprint()
        if license_data["machine_id"] != current_hw_id:
            return LicenseStatus(
                valid=False,
                error=f"License is bound to a different machine. (Current: {current_hw_id})"
            )
            
        # Check Expiry
        expiry = datetime.datetime.fromisoformat(license_data["expiry"])
        if datetime.datetime.now() > expiry:
            return LicenseStatus(valid=False, error="License has expired.")
        
        # License is valid
        return LicenseStatus(valid=True)

    except Exception as e:
        logger.error(f"License verification failed: {e}")
        return LicenseStatus(valid=False, error=f"Invalid license: {e}")

def verify_license_with_grace_period() -> LicenseStatus:
    """
    Verify license with offline grace period support.
    
    This function:
    1. Tries online validation if network is available
    2. Falls back to cached validation if offline and within grace period
    3. Returns LicenseStatus indicating validity and offline status
    """
    cache = LicenseCache()
    
    # Try online validation first
    if cache.is_online():
        logger.info("Network available, performing online license validation")
        status = verify_license_online()
        
        if status.valid:
            # Cache successful validation
            try:
                with open(LICENSE_FILE, "r") as f:
                    license_data = json.load(f)
                cache.cache_validation(license_data)
            except Exception as e:
                logger.warning(f"Failed to cache license validation: {e}")
        
        return status
    
    # Offline: check cached validation
    logger.info("Network unavailable, checking cached license validation")
    cached = cache.get_cached_validation()
    
    if cached:
        # Validate cached license file still exists and matches hardware
        try:
            if not LICENSE_FILE.exists():
                return LicenseStatus(valid=False, offline=True, error="License file not found (offline mode)")
            
            with open(LICENSE_FILE, "r") as f:
                license_data = json.load(f)
            
            # Check hardware ID matches
            current_hw_id = get_hardware_fingerprint()
            if license_data.get("machine_id") != current_hw_id:
                return LicenseStatus(
                    valid=False,
                    offline=True,
                    error="License hardware binding mismatch (offline mode)"
                )
            
            # Check expiry
            expiry = datetime.datetime.fromisoformat(license_data["expiry"])
            if datetime.datetime.now() > expiry:
                return LicenseStatus(valid=False, offline=True, error="License expired (offline mode)")
            
            # Calculate grace period end
            grace_until = datetime.datetime.fromtimestamp(cached['grace_until'])
            
            return LicenseStatus(
                valid=True,
                offline=True,
                grace_until=grace_until
            )
            
        except Exception as e:
            logger.error(f"Error validating cached license: {e}")
            return LicenseStatus(valid=False, offline=True, error=f"Error validating cached license: {e}")
    
    # No valid cache
    return LicenseStatus(
        valid=False,
        offline=True,
        error="No valid cached license found. Internet connection required for initial validation."
    )

def verify_license():
    """
    Verify the license file (backward compatibility).
    
    This function maintains the old interface but uses the new grace period logic.
    Raises LicenseError if invalid (no grace period for backwards compatibility).
    """
    status = verify_license_with_grace_period()
    
    if not status.valid:
        raise LicenseError(status.error or "License verification failed")
    
    if status.offline:
        logger.warning(f"License validated offline (grace period until {status.grace_until})")
    
    return True
