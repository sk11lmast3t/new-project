# VENTEX AI - INTEGRATION GUIDE

## Quick Start for Developers

This guide explains how to integrate the new production-ready modules into your existing Ventex AI codebase.

## Module Integration Checklist

### 1. Frontend Layout Integration

**File**: `ventex-ai/apps/desktop/src/App.vue`

Replace the current `AppLayout` with `DockLayout`:

```vue
<script setup lang="ts">
import { onMounted, onUnmounted, onErrorCaptured } from 'vue'
import { listen } from '@tauri-apps/api/event'
import { RouterView } from 'vue-router'
import { useAppStore } from './stores/app'
import DockLayout from './layouts/DockLayout.vue'  // NEW
import ErrorBoundary from './components/ErrorBoundary.vue'

const appStore = useAppStore()

let unlisten: (() => void) | undefined

onErrorCaptured((err, instance, info) => {
  console.error('Error captured:', err, info)
  return true
})

onMounted(async () => {
  appStore.initialize()
  unlisten = await listen('autosave-tick', () => {
    appStore.autoSave()
  })
})

onUnmounted(() => {
  if (unlisten) {
    unlisten()
  }
})
</script>

<template>
  <ErrorBoundary />
  <DockLayout>  <!-- Changed from AppLayout -->
    <RouterView />
  </DockLayout>
</template>
```

### 2. Backend Initialization

**File**: `ventex-ai/apps/ai-backend/main_api.py`

Add initialization at startup:

```python
from core.offline_enforcement import enforce_offline_mode
from core.path_safety import initialize_paths
from core.error_handling import LoggingSetup
from pathlib import Path
import os

# Initialize paths
app_data_dir = Path(os.environ.get('VENTEX_APP_DATA', Path.home() / '.ventex'))
initialize_paths(Path(__file__).parent, app_data_dir)

# Setup logging
LoggingSetup.setup_file_logging(app_data_dir / 'logs')
LoggingSetup.setup_console_logging(debug=os.environ.get('VENTEX_DEBUG') == '1')

# Enforce offline mode
if not enforce_offline_mode():
    logger.error("Offline enforcement failed")
    sys.exit(1)

# Continue with app initialization...
```

### 3. Inference Lifecycle Integration

**File**: `ventex-ai/apps/ai-backend/core/inference/service_manager.py`

Integrate lifecycle manager:

```python
from core.inference.lifecycle import InferenceLifecycleManager, InferenceState

class ServiceManager:
    def __init__(self):
        # ... existing code ...
        self.lifecycle_manager = InferenceLifecycleManager(timeout_seconds=600)
        
        # Register progress callback
        self.lifecycle_manager.register_progress_callback(self._on_progress)
    
    def _on_progress(self, progress):
        """Handle progress updates."""
        # Emit to frontend via WebSocket or event
        logger.info(f"Progress: {progress.stage} - {progress.progress*100:.1f}%")
    
    def generate_with_lifecycle(self, prompt, **kwargs):
        """Generate with lifecycle management."""
        if not self.lifecycle_manager.start_inference(
            self._generate_impl,
            prompt=prompt,
            **kwargs
        ):
            raise RuntimeError("Inference already running")
        
        # Wait for completion
        result = self.lifecycle_manager.get_result()
        error = self.lifecycle_manager.get_error()
        
        if error:
            raise RuntimeError(error)
        
        return result
    
    def _generate_impl(self, prompt, _cancel_event=None, _progress_callback=None, **kwargs):
        """Actual generation implementation."""
        # Check for cancellation
        if _cancel_event and _cancel_event.is_set():
            return None
        
        # Update progress
        if _progress_callback:
            _progress_callback(
                state=InferenceState.LOADING_MODELS,
                stage="loading_models",
                message="Loading AI models...",
            )
        
        # ... existing generation code ...
```

### 4. Blender Integration

**File**: `ventex-ai/apps/ai-backend/core/server.py`

Add Blender export endpoint:

```python
from core.blender_integration import detect_and_export_to_blender
from pathlib import Path

@app.post("/api/export/blender")
async def export_to_blender(request: dict):
    """Export models to Blender."""
    try:
        model_paths = [Path(p) for p in request.get('model_paths', [])]
        output_dir = Path(request.get('output_dir', '.'))
        
        success, message = detect_and_export_to_blender(model_paths, output_dir)
        
        return {
            'success': success,
            'message': message,
        }
    except Exception as e:
        logger.error(f"Blender export failed: {e}")
        return {
            'success': False,
            'message': str(e),
        }
```

### 5. System Checks

**File**: `ventex-ai/apps/ai-backend/main_api.py`

Add system check endpoint:

```python
from core.system_check import run_system_checks

@app.get("/api/system/checks")
async def get_system_checks():
    """Run system checks."""
    return run_system_checks()
```

### 6. Error Handling

**File**: `ventex-ai/apps/ai-backend/core/server.py`

Add error handling middleware:

```python
from core.error_handling import ErrorBoundary, DiagnosticsCollector
from pathlib import Path

error_boundary = ErrorBoundary("API Server")
diagnostics = DiagnosticsCollector(Path.home() / '.ventex')

@app.middleware("http")
async def error_handling_middleware(request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        error_info = error_boundary.handle_error(e)
        logger.error(f"Request failed: {error_info}")
        
        # Save diagnostics on error
        diagnostics.save_diagnostics()
        
        return {
            'error': error_info['user_message'],
            'type': error_info['error_type'],
        }
```

### 7. Tauri Commands

**File**: `ventex-ai/apps/desktop/src-tauri/src/commands.rs`

Update generate command to use lifecycle:

```rust
#[tauri::command]
pub async fn generate_3d(
    state: State<'_, AppState>,
    request: GenerateRequest,
) -> Result<GenerationResult, String> {
    info!("Starting 3D generation: {}", request.prompt);

    let start = std::time::Instant::now();

    // Call backend API with lifecycle support
    let client = reqwest::Client::new();
    let api_url = "http://localhost:8000/api/generate/pipeline";
    
    let pipeline_req = PipelineRequest {
        prompt: request.prompt.clone(),
        quality: request.quality,
        generate_textures: request.generate_textures,
    };

    // Backend now uses InferenceLifecycleManager internally
    let response = client.post(api_url)
        .json(&pipeline_req)
        .send()
        .await
        .map_err(|e| format!("API request failed: {}", e))?;

    // ... rest of implementation ...
}
```

## Configuration

### Environment Variables

Create `.env` file in project root:

```bash
# Debug mode
VENTEX_DEBUG=0

# Log level (DEBUG, INFO, WARNING, ERROR)
VENTEX_LOG_LEVEL=INFO

# Inference timeout (seconds)
VENTEX_INFERENCE_TIMEOUT=600

# Offline mode (strict enforcement)
VENTEX_OFFLINE_STRICT=1

# App data directory
VENTEX_APP_DATA=~/.ventex
```

### Settings File

Create `~/.ventex/config.json`:

```json
{
  "version": "1.0.0",
  "ui": {
    "theme": "dark",
    "layout": "default"
  },
  "inference": {
    "timeout_seconds": 600,
    "quality": 0.8,
    "generate_textures": true,
    "texture_resolution": 1024
  },
  "paths": {
    "models_dir": "~/.ventex/models",
    "projects_dir": "~/.ventex/projects",
    "cache_dir": "~/.ventex/cache"
  }
}
```

## Testing

### Unit Tests

**Python Backend**:

```bash
cd ventex-ai/apps/ai-backend

# Test lifecycle manager
pytest tests/test_lifecycle.py -v

# Test offline enforcement
pytest tests/test_offline_enforcement.py -v

# Test path safety
pytest tests/test_path_safety.py -v

# Test Blender integration
pytest tests/test_blender_integration.py -v

# All tests
pytest tests/ -v
```

**Frontend**:

```bash
cd ventex-ai/apps/desktop

# Test layout composable
npm run test -- composables/useDockLayout.ts

# All tests
npm run test
```

### Integration Tests

```bash
# Start backend
cd ventex-ai/apps/ai-backend
python main_api.py &

# Start frontend
cd ventex-ai/apps/desktop
npm run dev

# Run integration tests
npm run test:integration
```

## Troubleshooting

### Issue: Viewport flickers on layout change

**Solution**: Ensure `ViewportPanel.vue` is wrapped in `keep-alive`:

```vue
<template>
  <keep-alive>
    <ViewportPanel />
  </keep-alive>
</template>
```

### Issue: Inference doesn't start

**Solution**: Check that `InferenceLifecycleManager` is initialized:

```python
# In service_manager.py
self.lifecycle_manager = InferenceLifecycleManager(timeout_seconds=600)
```

### Issue: Blender not detected

**Solution**: Check Blender installation path:

```bash
# Windows
where blender

# Unix
which blender
```

### Issue: Offline enforcement fails

**Solution**: Check for cloud patterns in code:

```bash
grep -r "kubernetes\|k8s\|helm\|cluster" ventex-ai/
```

## Performance Optimization

### Frontend

1. **Lazy load panels**: Use dynamic imports for panel components
2. **Memoize computations**: Use `computed` for expensive calculations
3. **Debounce layout changes**: Avoid excessive re-renders

### Backend

1. **Model caching**: Cache loaded models in memory
2. **Batch processing**: Process multiple requests efficiently
3. **GPU memory management**: Clear cache between inferences

## Monitoring

### Logs

Check logs in `~/.ventex/logs/`:

```bash
# View today's logs
tail -f ~/.ventex/logs/ventex_$(date +%Y%m%d).log

# View errors only
grep ERROR ~/.ventex/logs/ventex_*.log
```

### Diagnostics

Collect diagnostics on error:

```python
from core.error_handling import DiagnosticsCollector
from pathlib import Path

collector = DiagnosticsCollector(Path.home() / '.ventex')
diagnostics_file = collector.save_diagnostics()
print(f"Diagnostics saved to: {diagnostics_file}")
```

## Next Steps

1. **Integrate modules** into your codebase using the checklist above
2. **Run tests** to verify integration
3. **Test offline mode** with network disabled
4. **Test Blender export** with Blender installed
5. **Deploy** using the installer

## Support

For issues or questions:

1. Check `DEVELOPMENT.md` for development setup
2. Check `API_DOCUMENTATION.md` for API reference
3. Check `ARCHITECTURE.md` for architecture details
4. Review test files for usage examples

## Conclusion

The production-ready modules are now ready for integration. Follow this guide to add them to your existing codebase with minimal disruption.
