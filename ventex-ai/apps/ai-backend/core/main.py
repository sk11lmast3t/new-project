import sys
import os
import signal
import time
import logging
from pathlib import Path

# Add repo root to sys.path to allow importing classic components
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT))

from core.config import settings
from core.utils import setup_logging
from core.inference.service_manager import ServiceManager
from core.server import create_ui
from core.licensing.license_check import verify_license, LicenseError

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    logger.info(f"Received signal {signum}, shutting down...")
    sys.exit(0)

def main():
    # 1. License Check (with offline grace period)
    from core.licensing.license_check import verify_license_with_grace_period
    
    license_status = verify_license_with_grace_period()
    
    if license_status.valid:
        if license_status.offline:
            logger.warning(
                f"License validated offline (grace period until {license_status.grace_until}). "
                "Internet connection recommended for license renewal."
            )
        else:
            logger.info("License verified successfully (online validation).")
    else:
        logger.critical(f"LICENSE ERROR: {license_status.error}")
        if license_status.offline:
            logger.critical(
                "Running in offline mode with no valid cached license. "
                "Internet connection required for license validation."
            )
            # Don't exit - allow limited functionality with warning
        else:
            print("*" * 60)
            print(f"CRITICAL ERROR: {license_status.error}")
            print("Please contact support or renew your license.")
            print("*" * 60)
            # In production, might want to exit here
            # For now, continue with warning to allow testing

    # 2. Service Management
    service_manager = ServiceManager()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        logger.info("Starting services...")
        service_manager.start_background_services()
        
        # 3. Launch UI
        logger.info("Launching UI...")
        app = create_ui(service_manager, enable_status_panel=False)
        app.launch(
            server_name="127.0.0.1",
            server_port=7860,
            share=False,
            quiet=True,
            show_error=True
        )
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt.")
    finally:
        logger.info("Stopping services...")
        service_manager.stop_all()

if __name__ == "__main__":
    main()
