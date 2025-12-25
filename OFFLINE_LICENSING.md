# Offline Licensing Guide

## Admin: Generating Keys & Licenses
1. **Generate Key Pair** (One time only):
   ```bash
   python gen_license.py --gen-keys
   ```
   Keep `private.pem` SECRET. Distribute `public.pem` with the app.

2. **Generate License for User**:
   - Ask User for their Hardware ID (displayed in logs or via helper tool).
   - Run:
     ```bash
     python gen_license.py --sign <USER_HARDWARE_ID> --days 365
     ```
   - Send `license.json` to the user.

## User: Activating License
1. Place `license.json` in the application root folder.
2. Run `run_app.bat`.
