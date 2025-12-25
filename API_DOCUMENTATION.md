"""
# API Documentation & Service Contracts

## Overview

This document provides technical specifications for all API services in the 3D Object Generation platform.

---

## 1. LLM Service API (Llama 3.1)

### Endpoint: `{AGENT_BASE_URL}`
Default: `http://localhost:8000`

### Health Check

**Request:**
```
GET /health/ready
```

**Response (Success):**
```
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "ready"
}
```

**Response (Not Ready):**
```
HTTP/1.1 503 Service Unavailable
```

### Chat Completion

**Request:**
```
POST /v1/chat/completions
Content-Type: application/json

{
  "model": "meta-llama/Llama-3.1-8B",
  "messages": [
    {
      "role": "user",
      "content": "Scene description or prompt here"
    }
  ],
  "temperature": 0.4,
  "top_p": 0.95,
  "max_tokens": 512
}
```

**Response:**
```json
{
  "id": "chatcmpl-xxxxx",
  "object": "text_completion",
  "created": 1702900000,
  "model": "meta-llama/Llama-3.1-8B",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Generated response here"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 50,
    "completion_tokens": 100,
    "total_tokens": 150
  }
}
```

### Error Responses

**Invalid Request:**
```json
{
  "error": {
    "message": "Invalid request format",
    "type": "invalid_request_error",
    "param": null
  }
}
```

**Rate Limited:**
```
HTTP/1.1 429 Too Many Requests

{
  "error": {
    "message": "Rate limit exceeded",
    "type": "rate_limit_error"
  }
}
```

---

## 2. TRELLIS 3D Generation API

### Endpoint: `{TRELLIS_BASE_URL}`
Default: `http://localhost:8001`

### Health Check

**Request:**
```
GET /health/ready
```

**Response (Success):**
```
HTTP/1.1 200 OK
```

### Generate 3D Model from Image

**Request:**
```
POST /generate
Content-Type: multipart/form-data

Parameters:
- image: <binary image data> (PNG/JPEG)
- format: "glb" or "gltf"
```

**Response (Success):**
```
HTTP/1.1 200 OK
Content-Type: model/gltf-binary

<binary GLB file data>
```

**Response (Content Filtered):**
```
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "CONTENT_FILTERED",
  "message": "The input image contains content that cannot be processed"
}
```

**Response (Invalid Image):**
```
HTTP/1.1 422 Unprocessable Entity

{
  "error": "INVALID_IMAGE",
  "message": "Image format not supported or image is corrupted"
}
```

### Timeouts

- Generation timeout: **300 seconds (5 minutes)**
- Max image size: **10 MB**
- Supported formats: **PNG, JPEG**

---

## 3. Agent Service (Griptape)

Handles multi-stage LLM reasoning for scene planning and prompt generation.

### Available Rules

**Input Classification Rule:**
- Classifies user input as scene/greeting/question/chat
- Output: Classification label

**Planning Rule:**
- Generates 20 object suggestions for the scene
- Output: List of objects with basic descriptions

**Prompt Generation Rule:**
- Creates image generation prompts for each object
- Output: List of 2D generation prompts

### Example Flow

```
User Input: "A cozy living room"
    ↓
Input Classification → "scene" (valid)
    ↓
Planning Rule → [sofa, coffee_table, lamp, ...]
    ↓
Prompt Generation Rule → [Detailed image prompt for sofa, ...]
    ↓
Return to UI
```

---

## 4. Image Generation Service (SANA Sprint)

### Configuration

- Model: `SANA Sprint 0.6B`
- Pipeline: Latent diffusion text-to-image
- Max resolution: `512x512`
- Batch processing: Supported

### GPU Memory Management

- Model automatically migrates to CPU if GPU VRAM < threshold
- Threshold: `config.SANA_GPU_MEMORY_THRESHOLD` (default: 2GB)
- Cleanup frequency: After batch generation

### Failure Modes

| Mode | Cause | Recovery |
|------|-------|----------|
| CUDA OOM | Insufficient GPU memory | Automatic CPU migration |
| Model Load Fail | Missing model weights | Download retry |
| Bad Prompt | Invalid text prompt | Skip object, log warning |

---

## 5. Model 3D Service (TRELLIS Wrapper)

### API Contract

```python
def generate_3d_model(image_path: str, output_dir: str) -> str:
    """
    Generate 3D model from 2D image.
    
    Args:
        image_path: Path to generated 2D image
        output_dir: Output directory for GLB file
    
    Returns:
        Path to generated GLB file
    
    Raises:
        TimeoutError: If generation exceeds 300s
        ContentFilteredError: If image violates content policy
        ValidationError: If image format is invalid
    """
```

### Error Handling

All service errors are caught and logged with context:
- Timestamp
- Service name
- Error type
- User-facing message

---

## 6. Licensing Service

### License File Format

**File:** `license.json`

```json
{
  "machine_id": "sha256_hash_of_hardware",
  "expiry": "2025-12-31T23:59:59",
  "signature": "base64_encoded_rsa_signature"
}
```

### License Verification Flow

1. **File Existence Check** → Fail if missing
2. **Signature Verification** → RSA-2048 PSS with SHA-256
3. **Hardware Binding** → Verify machine_id matches
4. **Expiry Check** → Verify not expired

### Security Properties

- ✅ Tamper-proof signatures
- ✅ Hardware-bound (cannot transfer between machines)
- ✅ Time-limited (expiry enforcement)
- ✅ Fail-closed design (reject if any check fails)

---

## 7. Configuration Service

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AGENT_BASE_URL` | `http://localhost:8000` | LLM service endpoint |
| `TRELLIS_BASE_URL` | `http://localhost:8001` | 3D service endpoint |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
| `GENERATED_IMAGES_DIR` | `./assets/generated_images` | Image output directory |
| `MODELS_DIR` | `./assets/models` | 3D model output directory |
| `DISABLE_LICENSE_CHECK` | `0` | Dev-mode only bypass (TEST MODE) |

### Configuration File

**File:** `config.py`

```python
# Model settings
AGENT_MODEL = "meta-llama/Llama-3.1-8B"
TRELLIS_MODEL = "TRELLIS-text-large"

# Service URLs
AGENT_BASE_URL = "http://localhost:8000"
TRELLIS_BASE_URL = "http://localhost:8001"

# Limits
MAX_PROMPT_LENGTH = 1000
MAX_SCENE_OBJECTS = 20
HEALTH_CHECK_TIMEOUT = 1.5
HEALTH_CHECK_RETRIES = 5

# Paths
BASE_DIR = Path(__file__).parent.parent
GENERATED_IMAGES_DIR = BASE_DIR / "assets" / "generated_images"
MODELS_DIR = BASE_DIR / "assets" / "models"
```

---

## 8. Error Handling Standards

### Standard Error Response Format

```json
{
  "error": {
    "type": "error_type",
    "message": "Human-readable description",
    "code": 400,
    "timestamp": "2025-12-16T10:30:45Z"
  }
}
```

### Common Error Codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 400 | Bad Request (validation failed) | Fix input and retry |
| 503 | Service Unavailable | Retry with backoff |
| 504 | Gateway Timeout | Wait and retry |
| 429 | Rate Limited | Implement backoff |

---

## 9. Performance Metrics

### Expected Latencies

| Operation | Target | P95 | P99 |
|-----------|--------|-----|-----|
| LLM Response (scene description) | 3-5s | 8s | 15s |
| Image Generation (per object) | 10-15s | 20s | 30s |
| 3D Generation (per object) | 30-60s | 120s | 180s |
| Health Check | <500ms | 1s | 2s |

### Resource Usage

| Component | Memory | GPU VRAM |
|-----------|--------|----------|
| LLM (Llama 3.1 8B) | 16GB | 16GB |
| TRELLIS | 8GB | 12GB |
| SANA Sprint | 4GB | 4GB |
| Total Recommended | 32GB | 24GB |

---

## 10. Testing & Validation

### Test Coverage

- ✅ License verification (valid/expired/tampered/bound)
- ✅ Health checks (success/timeout/connection error)
- ✅ Input validation (length/type/sanitization)
- ✅ Error handling (graceful degradation)
- ✅ GPU memory management (cleanup/migration)

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-mock

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=core --cov=services --cov-report=html

# Run specific test
pytest tests/test_licensing.py::TestLicenseVerification::test_valid_license_verification -v
```

---

## 11. Troubleshooting Guide

### LLM Service Not Ready

**Symptoms:** Health check returns 503, responses slow

**Steps:**
1. Check GPU memory: `nvidia-smi`
2. Review logs: `tail -f logs/llama_container.log`
3. Verify port: `netstat -an | grep 8000`
4. Restart service: `python nim_llm/run_llama.py`

### TRELLIS Service Timeout

**Symptoms:** 504 errors on 3D generation

**Steps:**
1. Increase timeout: Update `SERVICE_TIMEOUT` in config
2. Reduce batch size: Process fewer images at once
3. Check GPU: Ensure sufficient VRAM available
4. Review image quality: Ensure images are well-formed

### License Validation Fails

**Symptoms:** App exits with "LICENSE ERROR"

**Steps:**
1. Verify license.json exists in app root
2. Verify public.pem exists in app root
3. Check expiry date: `cat license.json | jq .expiry`
4. Regenerate license with correct hardware ID

---

## 12. Future Enhancement Roadmap

- [ ] Multi-user licensing with team support
- [ ] Usage-based metering & analytics
- [ ] API rate limiting per license tier
- [ ] Cloud-hosted license validation (future)
- [ ] Model fine-tuning pipeline
- [ ] Multi-GPU/distributed inference
- [ ] Progressive Web App version

"""
