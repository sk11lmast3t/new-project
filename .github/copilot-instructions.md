# AI Coding Agent Instructions for VENTEX AI

## Project Overview
VENTEX AI is a **100% offline, GPU-accelerated text-to-3D scene generation system**. It's a hybrid monorepo combining:
- **Desktop App**: Tauri v2 + Vue 3 (TypeScript) desktop client
- **AI Backend**: Python FastAPI service managing LLM + image generation + 3D models
- **Rust Core**: ONNX inference engine for model management
- **Marketing/Admin**: Next.js applications

**Critical Context**: This is a production-ready, licensed system with strict offline-first design, hardware binding, and secure architecture.

---

## Monorepo Structure & Key Patterns

### Package Structure
```
ventex-ai/
├── apps/desktop           # Tauri app (Vue 3, real-time 3D viewport)
├── apps/ai-backend        # Python FastAPI backend
├── apps/landing           # Next.js marketing site
├── apps/admin             # Next.js admin panel
├── packages/core          # Rust ONNX inference engine
├── pnpm-workspace.yaml    # PNPM workspaces (not npm!)
└── turbo.json             # Turborepo task orchestration
```

**Important**: Uses **pnpm 9.14.2** (strict hoisting), not npm. Turbo handles build orchestration.

### Service Boundaries (Never Cross!)
1. **Desktop UI** ↔ **Python FastAPI** (HTTP/WebSocket on localhost)
   - Desktop calls `/api/generate` for 3D scenes
   - Uses asset_id (job tracking) throughout pipeline
   
2. **Python Backend** ↔ **Subprocess Services** (socket-based)
   - LLM (NIM container) on isolated process
   - Image generation (SANA) on isolated process
   - 3D model generation (TRELLIS) on isolated process
   - **No shell execution**: Direct `sys.executable` with `Popen`

3. **Rust Core** ↔ **Desktop** (Tauri commands)
   - Model management, asset storage
   - License verification (hardware binding)

---

## Critical Architecture Decisions

### 1. Offline-First with Hardware Binding
- **License Verification**: RSA-2048 signed tokens tied to mainboard UUID + disk serial
- **FAIL-CLOSED Design**: No internet = license check still enforces validity
- **Development Mode**: Set `DISABLE_LICENSE_CHECK=1` env var (test only; never in production)
- **Files**: `core/licensing/license_check.py`, `packages/core/src/license.rs`

### 2. Job State Management (Deadlock Prevention)
- Each generation = unique `asset_id` (immutable for lifetime of task)
- State machine: `idle → generating → complete/error/cancelled`
- **Active job tracking**: `ServiceState.active_job_id` with timeout detection (3600s)
- **Lock pattern**: `asyncio.Lock()` with timeout to prevent deadlock
- **Location**: `apps/ai-backend/main_api.py`, lines ~67-100

### 3. GPU Resource Management
- **Always guarded**: `torch.cuda.empty_cache()` wrapped in try-except
- Called on: startup, completion, error, shutdown
- **Memory reset**: `torch.cuda.reset_peak_memory_stats()` when safe
- **Location**: `apps/ai-backend/main_api.py` - `_cleanup_gpu_memory_safe()` function

### 4. Subprocess Isolation (NOT Shell)
- LLM & Trellis run as **isolated LocalProcess**, not shell commands
- **Windows-specific**: `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP` flags
- Graceful termination via **socket-based termination server on port 12345**
- **Why**: Prevents shell injection, memory leaks, orphaned processes
- **Files**: `nim_llm/manager.py`, `nim_trellis/manager.py`

---

## Critical Developer Workflows

### Build & Run
```bash
# Install (one-time)
pnpm install

# Download AI models (~2GB, one-time)
make download-models

# Full development stack
pnpm dev              # Runs all apps via Turbo

# Specific apps
pnpm dev:desktop      # Desktop Tauri + Vue
pnpm dev:landing      # Next.js marketing
pnpm dev:admin        # Next.js admin

# Build everything
pnpm build

# Code quality
pnpm lint             # ESLint + Clippy
pnpm format           # Prettier + cargo fmt
pnpm test             # All tests
```

### Desktop App Startup Flow
1. **Desktop starts**: `pnpm dev:desktop` (Tauri + Vite)
2. **Backend starts** automatically (via `concurrently` in package.json)
   - FastAPI on `http://localhost:8000`
   - Vite dev server on `localhost:1420`
3. **License check**: On app startup (after Python imports)
4. **Service initialization**: LLM, image gen, 3D model services spin up

### Backend Architecture
- **Entry point**: `apps/ai-backend/main_api.py` (FastAPI)
- **Core logic**: `apps/ai-backend/core/` modules:
  - `main.py` - License verification entry point
  - `server.py` - Refactored UI orchestrator (calls ui_layout + event_handlers)
  - `state_management.py` - Global app state (ServiceState class)
  - `event_handlers.py` - Business logic handlers
  - `ui_layout.py` - Gradio component definitions
  - `validation.py` - Input sanitization
  - `config/settings.py` - Centralized config
  - `licensing/` - Hardware binding, JWT verification
  - `inference/service_manager.py` - Service lifecycle (health checks, retries)

### Python Testing
```bash
cd apps/ai-backend
pytest tests/ -v                      # Run all tests
pytest tests/test_licensing.py -v     # Licensing only
DISABLE_LICENSE_CHECK=1 pytest tests/ # Bypass license check in tests
```

---

## Conventions & Patterns

### State Management (Python Backend)
- **Single source of truth**: `ServiceState` class in `state_management.py`
- **Never share state directly**: Use methods with proper locking
- **Async patterns**: `asyncio.Lock()` with timeout, not threading locks
- **Job tracking**: Always use `asset_id` as the generation job ID

### Error Handling (Offline-First)
- **No internet assumed**: All error messages must work offline
- **Graceful degradation**: Service timeout → retry with backoff (5 attempts, 0.5s)
- **User-friendly errors**: Never expose stack traces in UI
- **Location**: `core/error_handling.py`

### Input Validation
- **ALL user inputs sanitized**: Scene descriptions (max 1000 chars), file paths (no traversal)
- **SQL/XSS prevention**: Use `validation.py` module
- **Path safety**: No `..` or absolute paths allowed
- **Location**: `core/validation.py`, `core/path_safety.py`

### Frontend (Vue 3 Desktop)
- **State management**: Pinia stores in `apps/desktop/src/stores/`
- **Components**: Located in `apps/desktop/src/components/`
- **Real-time 3D**: TresJS + WebGPU in viewport
- **File ops**: Tauri plugin (`@tauri-apps/plugin-fs`)
- **Asset export**: Direct Blender, Unity, Unreal export via Tauri

### Rust Core
- **Purpose**: ONNX inference, model encryption, asset management
- **License verification**: `packages/core/src/license.rs`
- **Pipeline**: `packages/core/src/pipeline.rs` (3D generation flow)
- **Minimal logic**: Mostly data structures; business logic in Python

---

## Integration Points & External Dependencies

### LLM Integration (NIM Container)
- **Service**: Isolated Python subprocess (not shell)
- **Communication**: HTTP to LLM service
- **Manager**: `apps/ai-backend/nim_llm/manager.py`
- **Graceful shutdown**: Socket-based termination on port 12345

### Image Generation (SANA)
- **Service**: Isolated subprocess (GPU-intensive)
- **Input**: Detailed text prompt from LLM
- **Output**: 512x512 image for 3D generation
- **Manager**: `apps/ai-backend/services/image_generation_service.py`

### 3D Model Generation (TRELLIS)
- **Service**: Isolated subprocess
- **Input**: Generated image from SANA
- **Output**: GLB/FBX 3D model
- **Manager**: `apps/ai-backend/services/model_3d_service.py`

### Asset Management (Tauri + Rust)
- **Storage**: Local filesystem (offline-first)
- **Encryption**: Optional (for model weights)
- **Blender Integration**: Direct asset import via Blender addon
- **Location**: `apps/ai-backend/blender/asset_importer.py`

---

## Non-Obvious Patterns & Gotchas

1. **asset_id != job_id**: In code, `asset_id` IS the job_id throughout the pipeline; don't create separate IDs
2. **WebSocket cleanup**: Disconnected clients are tracked in `websocket_connections` set; remove them on error
3. **GPU memory leaks**: Always call `torch.cuda.empty_cache()` with try-except guards
4. **Turbo caching**: Modify `turbo.json` outputs carefully; wrong outputs invalidate builds
5. **License check**: Happens in `core/main.py` before any service initialization; cannot skip in production
6. **Subprocess cleanup**: No `os._exit()` hard exits; use graceful shutdown with proper resource cleanup
7. **Path resolution**: Use `Path(__file__).parent` relative to repo root (config.py handles this)

---

## Testing & Validation

- **Python tests**: `pytest` in `apps/ai-backend/tests/`
- **Types**: TypeScript strict mode for all frontend code
- **Linting**: ESLint (Vue/TS), Clippy (Rust)
- **Pre-commit**: Husky hooks (format + lint before commit)
- **CI/CD**: GitHub Actions in `.github/workflows/`

---

## References
- [Architecture Details](ARCHITECTURE.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Development Guide](DEVELOPMENT.md)
- [Production Deployment](PRODUCTION_DEPLOYMENT.md)
- [Security Model](SECURITY.md)
- [Licensing System](OFFLINE_LICENSING.md)
