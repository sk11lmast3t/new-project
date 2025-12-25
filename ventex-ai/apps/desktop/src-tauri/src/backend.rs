//! Backend process management
//!
//! Handles starting, monitoring, and stopping the Python backend process.

use std::path::PathBuf;
use std::process::{Child, Command};
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tracing::{info, warn, error};
use reqwest::blocking::Client;

pub struct BackendManager {
    process: Arc<Mutex<Option<Child>>>,
    backend_dir: PathBuf,
    python_executable: String,
}

impl BackendManager {
    pub fn new(app_data_dir: PathBuf) -> Self {
        // Use Tauri resource directory or app data directory
        // Priority: 1. Resource directory (bundled), 2. App data directory, 3. Development fallback
        let backend_dir = if cfg!(debug_assertions) {
            // Development mode: look for backend relative to workspace
            let mut path = std::env::current_exe()
                .unwrap_or_default()
                .parent()
                .unwrap_or_default()
                .to_path_buf();
            
            // Try to find ventex-ai/apps/ai-backend
            while !path.join("ventex-ai").exists() && path.parent().is_some() {
                path = path.parent().unwrap().to_path_buf();
            }
            
            let dev_path = path.join("ventex-ai").join("apps").join("ai-backend");
            if dev_path.exists() {
                dev_path
            } else {
                // Fallback to app data directory even in dev
                app_data_dir.join("backend")
            }
        } else {
            // Production mode: try resource directory first, then app data
            // In Tauri v2, we can access resource directory via tauri::api::path::resource_dir
            // For now, try app data directory first (where installer extracts backend)
            // Then fallback to resource directory if available
            let app_data_backend = app_data_dir.join("backend");
            if app_data_backend.exists() {
                app_data_backend
            } else {
                // Try to get resource directory (would need app handle, but we don't have it here)
                // For now, use app data directory - installer should extract backend there
                app_data_dir.join("backend")
            }
        };

        // Determine Python executable
        let python_executable = std::env::var("VENTEX_PYTHON")
            .unwrap_or_else(|_| {
                // Try common Python executable names
                if cfg!(target_os = "windows") {
                    "python".to_string()
                } else {
                    "python3".to_string()
                }
            });

        Self {
            process: Arc::new(Mutex::new(None)),
            backend_dir,
            python_executable,
        }
    }

    pub fn start(&self) -> Result<(), String> {
        // Check if backend is already running
        if self.is_running() {
            info!("Backend is already running");
            return Ok(());
        }

        // Check if backend directory exists
        if !self.backend_dir.exists() {
            return Err(format!(
                "Backend directory not found: {}",
                self.backend_dir.display()
            ));
        }

        info!("Starting backend from: {}", self.backend_dir.display());

        let mut cmd = Command::new(&self.python_executable);
        cmd.arg("-m")
            .arg("uvicorn")
            .arg("main_api:app")
            .arg("--host")
            .arg("127.0.0.1")
            .arg("--port")
            .arg("8000")
            .current_dir(&self.backend_dir);

        // On Windows, detach process so it doesn't die when parent exits
        #[cfg(target_os = "windows")]
        {
            use std::os::windows::process::CommandExt;
            cmd.creation_flags(0x00000008 | 0x00000200); // DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        }

        match cmd.spawn() {
            Ok(child) => {
                info!("Backend process started with PID: {:?}", child.id());
                *self.process.lock().unwrap() = Some(child);

                // Wait a bit then check if it's actually running
                std::thread::sleep(Duration::from_secs(2));
                
                if self.wait_for_health(Duration::from_secs(10)).is_ok() {
                    info!("Backend health check passed");
                    Ok(())
                } else {
                    warn!("Backend started but health check failed");
                    // Don't fail - backend might still be starting
                    Ok(())
                }
            }
            Err(e) => {
                error!("Failed to start backend: {}", e);
                Err(format!("Failed to start backend: {}", e))
            }
        }
    }

    pub fn is_running(&self) -> bool {
        // Check if process is still alive
        if let Ok(Some(ref mut child)) = self.process.lock().unwrap().as_mut() {
            match child.try_wait() {
                Ok(Some(_)) => {
                    // Process has exited
                    *self.process.lock().unwrap() = None;
                    false
                }
                Ok(None) => true, // Process is still running
                Err(_) => false,
            }
        } else {
            // No process tracked, but check if service is responding
            self.check_health().is_ok()
        }
    }

    pub fn check_health(&self) -> Result<(), String> {
        let client = Client::builder()
            .timeout(Duration::from_secs(2))
            .build()
            .map_err(|e| format!("Failed to create HTTP client: {}", e))?;

        client
            .get("http://127.0.0.1:8000/health")
            .send()
            .map_err(|e| format!("Backend not responding: {}", e))?;

        Ok(())
    }

    pub fn wait_for_health(&self, timeout: Duration) -> Result<(), String> {
        let start = std::time::Instant::now();
        let mut attempt = 0;
        let max_attempts = (timeout.as_secs() / 2).max(1) as u32;

        while start.elapsed() < timeout && attempt < max_attempts {
            if self.check_health().is_ok() {
                return Ok(());
            }

            // Exponential backoff: 1s, 2s, 4s, etc.
            let delay = Duration::from_secs(1 << attempt.min(4));
            std::thread::sleep(delay);
            attempt += 1;
        }

        Err("Backend health check timeout".to_string())
    }

    pub fn stop(&self) {
        if let Ok(Some(mut child)) = self.process.lock().unwrap().take() {
            info!("Stopping backend process");
            
            #[cfg(target_os = "windows")]
            {
                // On Windows, try graceful termination first
                let _ = child.kill();
            }
            
            #[cfg(not(target_os = "windows"))]
            {
                // On Unix, try graceful termination
                let _ = child.kill();
            }
            
            let _ = child.wait();
        }
    }

    pub fn get_backend_dir(&self) -> &PathBuf {
        &self.backend_dir
    }
}

impl Drop for BackendManager {
    fn drop(&mut self) {
        self.stop();
    }
}

