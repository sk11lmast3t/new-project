# Production Deployment Guide

## Pre-Deployment Checklist

### Security Hardening

- [x] License check is FAIL-CLOSED (no dev-mode bypass in production)
  - Verify: `DISABLE_LICENSE_CHECK` env var is NOT set
  - Ensure: `public.pem` is bundled with release

- [x] Input validation enabled for all user inputs
  - Scene descriptions: Max 1000 chars, sanitized
  - File paths: No traversal allowed
  - Gallery data: Max 20 objects validated

- [x] No hardcoded credentials or secrets
  - Review: All config uses env vars or config files
  - Rotate: API keys, licenses before release

- [x] Error messages don't leak internals
  - Review: All error messages user-friendly
  - No stack traces in UI

### Service Reliability

- [x] Health checks have retry logic with exponential backoff
  - Configured: `HEALTH_CHECK_RETRIES = 5`
  - Configured: `HEALTH_CHECK_BACKOFF = 0.5s`

- [x] GPU memory cleanup on shutdown
  - Verified: `torch.cuda.empty_cache()` called
  - Verified: `gc.collect()` on service stop

- [x] Graceful degradation on service failures
  - Browser refresh: Returns to landing page (no hard exit)
  - Service timeout: Retries with backoff, shows status

- [x] Thread-safe state management
  - Verified: Threading locks in `ServiceManager`
  - Verified: Global state wrapped in `WorkspaceState` class

### Testing & Validation

- [x] Comprehensive test suite created
  - Location: `tests/` directory
  - Coverage: Licensing, services, event handlers
  - Run: `pytest tests/ -v`

- [x] No test data in production
  - Delete: `.git/` and development files from release
  - Include: Only necessary runtime files

### Documentation

- [x] API Documentation (`API_DOCUMENTATION.md`)
  - Service contracts documented
  - Error codes and examples provided
  - Performance metrics included

- [x] Configuration documentation (`config.py`)
  - All settings explained
  - Default values provided
  - Environment variables documented

---

## Deployment Steps

### Step 1: Environment Setup

```powershell
# 1. Create release directory
mkdir C:\Program Files\ChatTo3D
cd C:\Program Files\ChatTo3D

# 2. Extract application files
# Copy from release package

# 3. Set up Python environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt
pip install -r requirements-torch.txt
```

### Step 2: License Setup

```powershell
# 1. Get user's hardware ID (shown on first app launch)
python -c "from core.licensing.hardware_id import get_hardware_fingerprint; print(get_hardware_fingerprint())"

# 2. Generate license (admin only)
python gen_license.py --hardware_id "<HARDWARE_ID>" --days 365 > license.json

# 3. Verify license
python -c "from core.licensing.license_check import verify_license; verify_license(); print('License valid')"

# 4. Bundle public.pem with application
# Ensure public.pem is in app root directory
```

### Step 3: Pre-Flight Checks

```powershell
# 1. Verify license check is working
$env:DISABLE_LICENSE_CHECK = ""  # Ensure NOT set
python -c "from core.licensing.license_check import verify_license; verify_license()" 
# Should succeed or show LICENSE ERROR (expected if no license)

# 2. Check configuration
python -c "from core.config import settings; print(settings.AGENT_BASE_URL, settings.TRELLIS_BASE_URL)"

# 3. Test GPU access
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0)}')"

# 4. Run tests (optional but recommended)
pip install pytest pytest-mock
pytest tests/ -v --tb=short
```

### Step 4: Download Models

```powershell
# This prepares models so startup is faster
python download_models.py

# Expected models downloaded:
# - SANA Sprint 0.6B (1.5GB)
# - NSFW Prompt Detector (small)
# - Llama 3.1 8B (via NIM container)
# - TRELLIS model (via NIM container)
```

### Step 5: Launch Application

```powershell
# Method 1: Direct launch
python core\main.py

# Method 2: Background service
# Create shortcut or schedule task to run: python core\main.py

# Expected output:
# - License verified successfully
# - [AI] Initializing on user request...
# - Starting Gradio server on http://127.0.0.1:7860
```

---

## Monitoring & Maintenance

### Logging

**Log Location:** `logs/` directory

| File | Purpose |
|------|---------|
| `app.log` | Main application logs |
| `llama_container.log` | LLM service logs |
| `trellis_container.log` | 3D service logs |

**View Logs:**
```powershell
# Real-time tail
Get-Content logs\app.log -Tail 50 -Wait

# Last errors
Get-Content logs\app.log | Select-String "ERROR" | Tail -20
```

### Performance Monitoring

**GPU Memory:**
```powershell
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

**Service Health:**
```powershell
# LLM Service
curl http://localhost:8000/health/ready

# Trellis Service
curl http://localhost:8001/health/ready
```

### Common Issues & Resolution

| Issue | Symptom | Resolution |
|-------|---------|-----------|
| GPU Out of Memory | "CUDA out of memory" error | Reduce batch size, close other apps |
| License Expired | "License has expired" error | Generate new license with updated expiry |
| Service Timeout | "504 Gateway Timeout" | Increase `SERVICE_TIMEOUT`, check GPU |
| Port Conflict | "Address already in use" | Change port in `core/main.py` line ~60 |
| Model Download Fail | Stuck on "Loading models" | Check internet, restart, verify disk space |

---

## Updating Application

### Minor Updates (Patch)

```powershell
# 1. Backup current installation
Copy-Item "C:\Program Files\ChatTo3D" "C:\Program Files\ChatTo3D.backup" -Recurse

# 2. Update files
# Replace core/ and services/ directories

# 3. Restart application
# Kill existing python.exe, run core\main.py

# 4. Verify functionality
# Test scene generation
```

### Major Updates (Minor/Major version)

```powershell
# 1. Backup everything
Copy-Item "C:\Program Files\ChatTo3D" "C:\Program Files\ChatTo3D.v1.0.backup" -Recurse

# 2. Uninstall old environment
Remove-Item "C:\Program Files\ChatTo3D" -Recurse

# 3. Fresh installation (follow Deployment Steps above)

# 4. Restore user license (if still valid)
Copy-Item "C:\Program Files\ChatTo3D.v1.0.backup\license.json" "C:\Program Files\ChatTo3D\"

# 5. Test thoroughly
pytest tests/ -v
```

---

## Scaling Considerations

### For Single User (Current)

✅ Sufficient resources:
- 1x NVIDIA GPU (16GB+ VRAM)
- 32GB system RAM
- 100GB disk (for models + cache)

### For Team/Multi-User (Future)

⚠️ Recommended changes:
- Implement queue-based job processing
- Add Redis for job queue and caching
- Move to cloud licensing server
- Implement usage metering
- Add load balancer for multiple instances

### Performance Tuning

| Setting | Current | Bottleneck | Optimization |
|---------|---------|-----------|--------------|
| Batch Size (images) | 20 | GPU memory | Reduce to 10-15 |
| LLM Model | 8B | Latency | Switch to 7B or 13B |
| TRELLIS Model | large | Speed | Try `base` variant |
| Cache Retention | 2GB | Memory | Clear after export |

---

## Disaster Recovery

### Backup Strategy

**Daily Backups:**
```powershell
# Script: backup-daily.ps1
$backupdir = "C:\Backups\ChatTo3D"
$appdir = "C:\Program Files\ChatTo3D"

Copy-Item "$appdir\license.json" "$backupdir\license.json.$(Get-Date -Format 'yyyyMMdd_HHmmss')" -Force
Copy-Item "$appdir\logs" "$backupdir\logs.$(Get-Date -Format 'yyyyMMdd')" -Recurse -Force
```

**Schedule:**
```powershell
# Create scheduled task
$trigger = New-ScheduledTaskTrigger -Daily -At 2:00AM
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "C:\backup-daily.ps1"
Register-ScheduledTask -TaskName "ChatTo3D-Backup" -Trigger $trigger -Action $action
```

### Recovery Procedures

**From Corrupted License:**
1. Contact support with original license purchase email
2. Provide hardware ID: `python -c "from core.licensing.hardware_id import get_hardware_fingerprint; print(get_hardware_fingerprint())"`
3. Receive new license.json
4. Place in app root and restart

**From Corrupted Models:**
1. Delete `./assets/` and model cache
2. Run `python download_models.py`
3. Restart application

---

## Support & Escalation

### Support Channels

| Issue Type | Channel | Response Time |
|-----------|---------|---------------|
| License/Billing | support@company.com | 24 hours |
| Technical Bug | github.com/issues | 48 hours |
| Security | security@company.com | 4 hours |
| Critical Outage | oncall@company.com | 1 hour |

### Debug Information

When contacting support, provide:
```
Application Version: 1.0.0
OS: Windows 11 22H2
GPU: NVIDIA RTX 4090
Python: 3.11.5
License Expiry: 2025-12-16

Error Log:
[Paste last 50 lines from logs/app.log]

GPU Info:
[Output of nvidia-smi]

Config:
[Output of python -c "from core.config import settings; print(settings)"]
```

---

## Appendix: Configuration Reference

See `core/config.py` for all available settings and environment variables.

See `API_DOCUMENTATION.md` for service API contracts.

See `tests/` directory for integration test examples.
