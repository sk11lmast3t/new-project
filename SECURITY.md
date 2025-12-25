# Security & Threat Model

## Threat Model
- **Unauthorized Distribution**: Mitigated by Hardware-Bound Licensing.
- **Tampering**: Mitigated by RSA Signatures on License Files.
- **Data Leakage**: Mitigated by Offline-First design; Debug mode disabled in production.

## DRM Implementation
- **Hardware ID**: Combinations of `wmic csproduct get uuid` and `diskdrive get serialnumber`.
- **Signature**: Ed25519 or RSA signature verification via `cryptography` library.
- **Guard**: `@drm_protected` decorator (ready to be applied to critical paths).

## Configuration
- Secrets should be stored in `secret.key` (if applicable) or encrypted config.
- `core/config/settings.py` avoids hardcoding passwords in source where possible.
