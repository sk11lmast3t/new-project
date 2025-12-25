# System Architecture

## Layers
1. **Entry Point** (`core/main.py`)
   - Handles signal intercepts.
   - Verifies License (`core/licensing`).
   - Starts Service Manager.

2. **Service Layer** (`core/inference/service_manager.py`)
   - Manages local AI containers (NIMs).
   - Handles Termination Server (socket).
   - Ensures robust shutdown.

3. **UI Layer** (`core/server.py`)
   - Gradio-based interface.
   - Connects to Services via HTTP (Localhost).
   - Uses `core/utils.py` for helpers.

4. **Configuration** (`core/config/settings.py`)
   - Centralized settings.
   - Path resolution relative to repo root.

## Security
- **Offline First**: No external calls required after model download.
- **Licensing**: RSA-2048 signed JSON web tokens (JWT-style).
- **Hardware Binding**: Locks license to Mainboard UUID + Disk Serial.
