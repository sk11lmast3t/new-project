# Development & Architecture Guide

## Project Structure Overview

```
core/                           # Core application logic
├── main.py                     # Entry point, license check
├── server.py                   # Gradio UI orchestrator (REFACTORED)
├── event_handlers.py           # UI event handlers (NEW)
├── ui_layout.py                # Gradio component definitions (NEW)
├── state_management.py         # Application state & transitions (NEW)
├── validation.py               # Input validation & sanitization (NEW)
├── config.py                   # Configuration & settings
├── utils.py                    # Logging, GPU utilities
├── config/
│   └── settings.py             # Centralized settings
├── inference/
│   └── service_manager.py      # LLM/Trellis lifecycle (HARDENED)
└── licensing/
    ├── license_check.py        # License verification (SECURED)
    ├── hardware_id.py          # Hardware fingerprinting
    └── drm_guard.py            # DRM decorator

services/                       # Business logic services
├── agent_service.py            # LLM multi-stage reasoning
├── image_generation_service.py # SANA text-to-image
├── model_3d_service.py         # TRELLIS image-to-3D wrapper
└── guardrail_service.py        # Content safety checks

components/                     # Gradio UI components
├── chat_interface.py           # Scene input & LLM flow
├── image_gallery.py            # Generated image gallery
├── image_card.py               # Individual object card
├── blender_export.py           # 3D export to Blender
├── modal.py                    # Modal dialogs
└── status_panel.py             # Service status display

tests/                          # Test suite (NEW)
├── test_licensing.py           # License verification tests
├── test_service_manager.py     # Service lifecycle tests
├── test_event_handlers.py      # Event handler tests
├── conftest.py                 # Pytest configuration
└── __init__.py

docs/                           # Documentation
├── API_DOCUMENTATION.md        # Service contracts (EXPANDED)
├── PRODUCTION_DEPLOYMENT.md    # Deployment guide (NEW)
└── ARCHITECTURE.md             # System design
```

---

## Key Architectural Changes

### 1. UI Layer Refactoring (server.py)

**Before:** 313-line monolithic file mixing UI, state, and business logic

**After:** Separated into 3 focused modules:

```
server.py (30 lines)
├── Imports and orchestration
└── create_ui() uses:
    ├── ui_layout.py (140 lines) - UI components only
    ├── event_handlers.py (200 lines) - Business logic
    └── state_management.py (150 lines) - State & transitions
```

**Benefits:**
- ✅ Easier to test (testable classes vs functions)
- ✅ Clearer responsibilities
- ✅ Reduced cognitive load
- ✅ Reusable components

### 2. Security Hardening

**License Check:**
- ❌ Removed dev-mode fallback (FAIL-OPEN vulnerability)
- ✅ Explicit `DISABLE_LICENSE_CHECK=1` env var for testing only
- ✅ Clear documentation that it's TEST MODE ONLY

**Service Manager:**
- ❌ Removed `os._exit()` hard exit on browser refresh
- ✅ Graceful shutdown with proper resource cleanup
- ✅ Health check retries with exponential backoff

**Input Validation:**
- ✅ New `core/validation.py` module
- ✅ All user inputs sanitized and validated
- ✅ SQL injection, XSS, path traversal prevention

### 3. Reliability Improvements

**Service Manager:**
- ✅ Thread-safe state management with locks
- ✅ Health check retries (5 attempts, 0.5s backoff)
- ✅ Automatic GPU memory cleanup
- ✅ Better error logging and diagnostics

**Event Handlers:**
- ✅ Comprehensive error handling
- ✅ User-friendly error messages
- ✅ Service health verification before operations
- ✅ Graceful degradation on failures

---

## Code Organization Principles

### 1. Single Responsibility

Each module has ONE reason to change:

| Module | Responsibility | Changes When |
|--------|-----------------|--------------|
| `ui_layout.py` | UI component creation | Design changes |
| `event_handlers.py` | Business logic | Workflow changes |
| `state_management.py` | Application state | State machine changes |
| `validation.py` | Input validation | Security/validation rules change |
| `service_manager.py` | Service lifecycle | Service strategy changes |

### 2. Dependency Injection

Services are passed to handlers (testable):

```python
# Before: Tightly coupled
def process_scene():
    agent_service = AgentService()  # Hard dependency
    result = agent_service.run()

# After: Dependency injection
class EventHandlers:
    def __init__(self, agent_service):
        self.agent_service = agent_service  # Injected
    
    def process_scene(self):
        result = self.agent_service.run()
```

**Benefits:**
- ✅ Easy to mock for testing
- ✅ Easy to swap implementations
- ✅ No hidden dependencies

### 3. Error Handling Strategy

**Fail-Closed Design:**
- License check: Reject if invalid (not allow)
- Input validation: Reject if doesn't pass (not proceed)
- Service health: Retry if unavailable (not skip)

**User-Friendly Errors:**
```python
# Bad: Technical error
"Invalid request format"

# Good: Actionable error
"Scene description too short. Please provide at least 5 characters."
```

---

## Testing Strategy

### Test Coverage Goals

| Module | Coverage | Tests |
|--------|----------|-------|
| `licensing` | 95% | Valid/expired/tampered/bound |
| `service_manager` | 90% | Lifecycle/health/cleanup |
| `event_handlers` | 85% | Scene/health/generation |
| `validation` | 100% | All input types |

### Running Tests

```bash
# Install dependencies
pip install pytest pytest-mock pytest-cov

# Run all tests with coverage
pytest tests/ -v --cov=core --cov=services --cov-report=html

# Run specific test file
pytest tests/test_licensing.py -v

# Run specific test
pytest tests/test_licensing.py::TestLicenseVerification::test_valid_license_verification -v

# Run with output
pytest tests/ -v -s  # -s shows print statements
```

### Creating New Tests

```python
# tests/test_feature.py
import pytest
from unittest.mock import MagicMock, patch

class TestFeature:
    """Test suite for feature."""
    
    @pytest.fixture
    def mock_service(self):
        """Create mock service."""
        return MagicMock()
    
    def test_feature_success(self, mock_service):
        """Test successful feature execution."""
        mock_service.method.return_value = True
        
        # Test code here
        assert mock_service.method() == True
    
    @patch('module.external_function')
    def test_with_patch(self, mock_external):
        """Test with external function mocked."""
        mock_external.return_value = "mocked"
        
        # Test code here
```

---

## Development Workflow

### Setting Up Development Environment

```bash
# 1. Clone repository
git clone <repo>
cd 3d-object-generation

# 2. Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
pip install -r requirements-torch.txt

# 4. Set dev environment
set DISABLE_LICENSE_CHECK=1  # Windows
export DISABLE_LICENSE_CHECK=1  # Linux/Mac

# 5. Run tests
pytest tests/ -v

# 6. Start development server
python core/main.py
```

### Making Changes

1. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Modify code**
   - Keep changes focused
   - Add tests for new functionality
   - Update docstrings

3. **Run tests**
   ```bash
   pytest tests/ -v
   pytest tests/ --cov=core --cov-report=term-missing
   ```

4. **Commit changes**
   ```bash
   git add .
   git commit -m "feat: describe your change clearly"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   # Create PR on GitHub
   ```

### Code Review Checklist

- [ ] All tests pass: `pytest tests/ -v`
- [ ] Code follows style: Clear variable names, type hints
- [ ] Security: No hardcoded secrets, proper validation
- [ ] Documentation: Updated docstrings and comments
- [ ] Error handling: No bare `except:` clauses
- [ ] Logging: Appropriate log levels
- [ ] Performance: No obvious bottlenecks

---

## Common Development Tasks

### Adding a New Service

1. Create service class in `services/new_service.py`
2. Implement required interface
3. Add to dependency injection in `server.py`
4. Create tests in `tests/test_new_service.py`
5. Update `API_DOCUMENTATION.md`

### Adding a New Event Handler

1. Add method to `EventHandlers` class
2. Import in `server.py`
3. Wire up in event chain
4. Add tests in `tests/test_event_handlers.py`

### Modifying Configuration

1. Update `core/config.py`
2. Document in `API_DOCUMENTATION.md`
3. Update `.env` example
4. Add test for new setting

### Adding Input Validation

1. Add validator function to `core/validation.py`
2. Add test in `tests/test_validation.py` (would be created)
3. Use in event handler

---

## Debugging Tips

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
```

### Inspect Service State

```python
# In Python REPL
from core.inference.service_manager import ServiceManager
manager = ServiceManager()
print(f"LLM started: {manager.llm_started}")
print(f"Trellis started: {manager.trellis_started}")
print(f"Both alive: {manager.is_alive()}")
```

### Check GPU Memory

```bash
nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv,noheader
```

### Monitor Services

```bash
# Terminal 1: Watch LLM logs
tail -f logs/llama_container.log

# Terminal 2: Watch Trellis logs
tail -f logs/trellis_container.log

# Terminal 3: Watch app logs
tail -f logs/app.log
```

---

## Performance Optimization Guide

### Profiling Code

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Code to profile
agent_service.run("test prompt")

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Print top 10 functions
```

### Common Bottlenecks

| Bottleneck | Symptom | Solution |
|-----------|---------|----------|
| GPU OOM | CUDA error | Reduce batch size |
| Model load | Slow startup | Use smaller model variant |
| Inference | Slow responses | Increase GPU VRAM |
| I/O | Disk thrashing | SSD for asset cache |

### Optimization Checklist

- [x] GPU memory management (model migration)
- [x] Lazy loading of models
- [x] Batch processing for image generation
- [x] Cache long-lived objects
- [ ] Consider model quantization
- [ ] Profile real workloads

---

## Future Improvements

### Short Term (Next Sprint)

- [ ] Add integration test for full workflow
- [ ] Implement request rate limiting
- [ ] Add performance metrics/telemetry
- [ ] Create admin dashboard

### Medium Term (1-2 Quarters)

- [ ] Multi-user support with per-user licenses
- [ ] Cloud-based licensing service
- [ ] Distributed inference support
- [ ] Model fine-tuning pipeline

### Long Term (Roadmap)

- [ ] SaaS platform
- [ ] Mobile app
- [ ] API service tier
- [ ] Marketplace for models

---

## References

- [Architecture Documentation](ARCHITECTURE.md)
- [API Contracts](API_DOCUMENTATION.md)
- [Production Deployment](PRODUCTION_DEPLOYMENT.md)
- [Python Best Practices](https://pep8.org/)
- [Gradio Documentation](https://gradio.app/)
- [Griptape Documentation](https://docs.griptape.ai/)
