"""
Build-time constants for VENTEX AI Backend.

These constants are set at build time and embedded in the application.
Used for version reporting, feature flags, and deployment metadata.
"""

# Version information
VERSION = "0.1.0"
BUILD_DATE = "2025-01-22"  # Updated at build time by CI/CD
BUILD_COMMIT = "unknown"    # Updated at build time by CI/CD
BUILD_NUMBER = "1"          # Updated at build time by CI/CD

# Feature flags (production-ready checks)
FEATURES = {
    "offline_mode": True,          # Application is 100% offline
    "gpu_required": True,           # Requires GPU for inference
    "license_enforcement": True,    # License validation enabled
    "telemetry_enabled": False,     # No telemetry in offline mode
    "network_access": False,        # No network access allowed
}

# Deployment metadata
DEPLOYMENT = {
    "target": "desktop",            # Desktop application
    "installer": True,              # Installed via MSI/DMG/DEB
    "updater": True,                # Auto-update capable
    "portable": False,              # Not a portable build
}

# Minimum system requirements
SYSTEM_REQUIREMENTS = {
    "min_gpu_vram_gb": 6,           # Minimum GPU VRAM
    "min_system_ram_gb": 8,         # Minimum system RAM
    "min_disk_space_gb": 50,        # Minimum disk space for models + cache
    "min_python_version": "3.10",   # Minimum Python version
}

# Default paths (relative to user's app data directory)
DEFAULT_PATHS = {
    "models_dir": "models",         # AI model storage
    "cache_dir": "cache",           # Generated assets cache
    "logs_dir": "logs",             # Application logs
    "config_dir": "config",         # User configuration
    "projects_dir": "projects",     # User projects
}

# Service health check configuration
HEALTH_CHECK = {
    "enabled": True,                # Health checks enabled
    "interval_secs": 30,            # Check every 30 seconds
    "timeout_secs": 10,             # 10 second timeout per check
    "max_retries": 3,               # Retry failed checks 3 times
    "backoff_factor": 2,            # Exponential backoff multiplier
}

# GPU memory management
GPU_MEMORY = {
    "cleanup_on_startup": True,     # Clear GPU cache on startup
    "cleanup_on_shutdown": True,    # Clear GPU cache on shutdown
    "cleanup_on_error": True,       # Clear GPU cache on error
    "cleanup_interval_secs": 300,   # Periodic cleanup every 5 minutes
    "warning_threshold_gb": 14.4,   # Warn when usage exceeds this
}

# Job state management
JOB_STATE = {
    "timeout_secs": 3600,           # 1 hour job timeout
    "max_concurrent_jobs": 1,       # Only 1 generation at a time
    "stale_job_detection": True,    # Detect and recover from stale jobs
}

# Offline enforcement
OFFLINE_ENFORCEMENT = {
    "enabled": True,                # Offline compliance checks
    "fail_on_violation": False,     # Log violations but don't fail
    "network_timeout_secs": 5,      # Network check timeout
}

def get_version_string() -> str:
    """Get full version string with build metadata."""
    if BUILD_COMMIT == "unknown":
        return f"v{VERSION}"
    return f"v{VERSION}-{BUILD_COMMIT[:7]}"

def get_build_info() -> dict:
    """Get full build information dictionary."""
    return {
        "version": VERSION,
        "version_string": get_version_string(),
        "build_date": BUILD_DATE,
        "build_commit": BUILD_COMMIT,
        "build_number": BUILD_NUMBER,
        "features": FEATURES,
        "deployment": DEPLOYMENT,
        "system_requirements": SYSTEM_REQUIREMENTS,
    }

# Export commonly used constants
__all__ = [
    "VERSION",
    "BUILD_DATE",
    "BUILD_COMMIT",
    "BUILD_NUMBER",
    "FEATURES",
    "DEPLOYMENT",
    "SYSTEM_REQUIREMENTS",
    "DEFAULT_PATHS",
    "HEALTH_CHECK",
    "GPU_MEMORY",
    "JOB_STATE",
    "OFFLINE_ENFORCEMENT",
    "get_version_string",
    "get_build_info",
]
