# VENTEX AI - PRODUCTION MODULES

## Overview

This directory contains production-ready modules for Ventex AI, a professional desktop IDE for text-to-3D model generation.

## New Modules

### Frontend Modules

#### 1. `src/composables/useDockLayout.ts`
Layout management composable for dockable panels.

**Features**:
- Persistent layout state via localStorage
- Panel visibility control
- Layout reset functionality
- Viewport GPU context preservation

**Usage**:
```typescript
import { useDockLayout } from '@/composables/useDockLayout'

const { layoutState, resetLayout, togglePanel } = useDockLayout()
```

#### 2. `src/layouts/DockLayout.vue`
Main dockable layout component using dockview-vue.

**Features**:
- IDE-grade dockable panels
- Default layout (Left: Prompt, Center: Viewport, Right: Properties, Bottom: Logs)
- Layout controls
- Professional styling

**Usage**:
```vue
<template>
  <DockLayout>
    <RouterView />
  </DockLayout>
</template>
```

#### 3. `src/components/panels/ViewportPanel.vue`
3D viewport panel wrapper.

**Critical**: Never unmounts (keep-alive at parent level)

**Features**:
- GPU context preservation
- Viewport info overlay
- Smooth transitions

#### 4. `src/components/panels/PropertiesPanel.vue`
Object properties and export panel.

**Features**:
- Scene outliner
- Object properties editor
- Export to Blender button
- Delete object button

#### 5. `src/components/panels/LogsPanel.vue`
Generation logs and status panel.

**Features**:
- Real-time log display
- Auto-scroll functionality
- Log level filtering
- Clear logs button

### Backend Modules

#### 1. `core/inference/lifecycle.py`
Inference lifecycle manager with strict controls.

**Features**:
- Single inference at a time (global lock)
- Cancellation support
- Timeout watchdog
- Progress tracking
- Graceful failure recovery

**Usage**:
```python
from core.inference.lifecycle import InferenceLifecycleManager

manager = InferenceLifecycleManager(timeout_seconds=600)
manager.start_inference(inference_fn, *args, **kwargs)
result = manager.get_result()
```

#### 2. `core/offline_enforcement.py`
Offline enforcement and compliance validation.

**Features**:
- Cloud infrastructure pattern detection
- Compliance reporting
- Network adapter diagnostics
- Startup validation

**Usage**:
```python
from core.offline_enforcement import enforce_offline_mode

if not enforce_offline_mode():
    sys.exit(1)
```

#### 3. `core/blender_integration.py`
Blender detection and model export.

**Features**:
- Safe Blender detection
- Model export to Blender
- Graceful failure handling
- Cross-platform support

**Usage**:
```python
from core.blender_integration import detect_and_export_to_blender

success, message = detect_and_export_to_blender(model_paths, output_dir)
```

#### 4. `core/path_safety.py`
OS-safe path handling and validation.

**Features**:
- OS-aware path resolution
- Runtime path validation
- Safe temp directory usage
- Permission checking

**Usage**:
```python
from core.path_safety import get_path_resolver

resolver = get_path_resolver()
app_data_dir = resolver.get_app_data_dir()
```

#### 5. `core/system_check.py`
System validation and pre-flight checks.

**Features**:
- OS validation
- Python version check
- Disk space validation
- RAM validation
- GPU availability check
- Blender detection

**Usage**:
```python
from core.system_check import run_system_checks

results = run_system_checks()
```

#### 6. `core/error_handling.py`
Error handling, logging, and diagnostics.

**Features**:
- Error boundaries
- User-friendly error messages
- Local log files with rotation
- Diagnostics collection
- Debug mode support

**Usage**:
```python
from core.error_handling import ErrorBoundary, LoggingSetup

LoggingSetup.setup_file_logging(log_dir)
boundary = ErrorBoundary("MyContext")
error_info = boundary.handle_error(exception)
```

## Integration

### Quick Start

1. **Review** `PRODUCTION_IMPLEMENTATION.md` for overview
2. **Follow** `INTEGRATION_GUIDE.md` for step-by-step integration
3. **Run** tests to verify
4. **Deploy** using installer

### Key Integration Points

1. **Frontend Layout**
   - Replace `AppLayout` with `DockLayout` in `App.vue`
   - Ensure `ViewportPanel` is wrapped in `keep-alive`

2. **Backend Initialization**
   - Call `initialize_paths()` at startup
   - Call `LoggingSetup.setup_file_logging()` at startup
   - Call `enforce_offline_mode()` at startup

3. **Inference**
   - Use `InferenceLifecycleManager` for all inference
   - Register progress callbacks
   - Handle cancellation

4. **Error Handling**
   - Use `ErrorBoundary` for error handling
   - Use `LoggingSetup` for logging
   - Collect diagnostics on error

## Testing

### Unit Tests

```bash
# Test lifecycle manager
pytest tests/test_lifecycle.py -v

# Test all backend modules
pytest tests/ -v
```

### Integration Tests

```bash
# Start backend
python main_api.py &

# Start frontend
npm run dev

# Run integration tests
npm run test:integration
```

## Documentation

- **PRODUCTION_IMPLEMENTATION.md** - Complete implementation guide
- **INTEGRATION_GUIDE.md** - Step-by-step integration instructions
- **PRODUCTION_DELIVERY_SUMMARY.md** - Delivery summary
- **DEPLOYMENT_CHECKLIST.md** - Pre-deployment checklist

## Performance

### Targets
- Startup: < 3 seconds
- Model loading: < 30 seconds (first time)
- Inference: < 5 minutes (typical)
- Memory: < 8 GB (with models)
- GPU memory: < 12 GB (with models)

### Optimization Tips
- Use `keep-alive` for viewport
- Lazy load panel components
- Cache loaded models
- Clear GPU cache between inferences

## Monitoring

### Logs
- Location: `~/.ventex/logs/ventex_YYYYMMDD.log`
- Rotation: 10 MB, 5 backups
- Format: Structured with timestamps

### Diagnostics
- Location: `~/.ventex/diagnostics/`
- Format: JSON
- Collected on error

### Debug Mode
```bash
export VENTEX_DEBUG=1
export VENTEX_LOG_LEVEL=DEBUG
```

## Architecture

```
Ventex AI
├── Frontend (Vue 3 + Tauri)
│   └── DockLayout (IDE-grade UI)
│       ├── PromptPanel
│       ├── ViewportPanel (GPU context preserved)
│       ├── PropertiesPanel
│       └── LogsPanel
│
├── Backend (Python + FastAPI)
│   ├── InferenceLifecycleManager
│   ├── OfflineEnforcer
│   ├── BlenderIntegration
│   ├── PathResolver
│   ├── SystemChecker
│   └── ErrorBoundary
│
└��─ Local Storage
    ├── ~/.ventex/config.json
    ├── ~/.ventex/layout.json
    ├── ~/.ventex/license.json
    ├── ~/.ventex/models/
    ├── ~/.ventex/projects/
    ├── ~/.ventex/logs/
    └── ~/.ventex/diagnostics/
```

## Key Features

✅ **Professional UX**
- IDE-grade dockable panels
- Persistent layout state
- Smooth viewport transitions

✅ **Stability**
- Single inference lock
- Timeout protection
- Cancellation support
- Graceful error recovery

✅ **Offline-First**
- Zero cloud dependencies
- Compliance validation
- Local-only operation

✅ **Safety**
- OS-aware path handling
- Permission validation
- Error boundaries
- User-friendly messages

✅ **Professional**
- Comprehensive logging
- Diagnostic collection
- System validation
- Clear documentation

## Support

For issues or questions:

1. Check `DEVELOPMENT.md` for development setup
2. Check `API_DOCUMENTATION.md` for API reference
3. Check `ARCHITECTURE.md` for architecture details
4. Review test files for usage examples

## License

Same as Ventex AI main project

## Conclusion

These production-ready modules provide a professional, stable, and reliable foundation for Ventex AI. They are ready for immediate integration and deployment.

**Status**: Production Ready ✅
