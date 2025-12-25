import subprocess
import hashlib
import platform
import logging

logger = logging.getLogger(__name__)

def get_windows_uuid():
    """Get Windows Machine UUID."""
    try:
        cmd = "wmic csproduct get uuid"
        output = subprocess.check_output(cmd, shell=True).decode().split('\n')[1].strip()
        return output
    except Exception as e:
        logger.error(f"Failed to get UUID: {e}")
        return "UNKNOWN_UUID"

def get_disk_serial():
    """Get Main Disk Serial Number."""
    try:
        cmd = "wmic diskdrive get serialnumber"
        output = subprocess.check_output(cmd, shell=True).decode().split('\n')[1].strip()
        return output
    except Exception as e:
        logger.error(f"Failed to get Disk Serial: {e}")
        return "UNKNOWN_DISK"

def get_hardware_fingerprint():
    """Generate a SHA-256 hash of the machine's hardware ID."""
    uuid = get_windows_uuid()
    disk = get_disk_serial()
    raw_id = f"{uuid}-{disk}-{platform.node()}"
    return hashlib.sha256(raw_id.encode()).hexdigest()
