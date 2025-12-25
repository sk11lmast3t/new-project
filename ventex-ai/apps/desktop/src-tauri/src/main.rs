//! VENTEX AI Desktop Application
//!
//! Tauri v2 backend with integrated AI inference.

#![cfg_attr(
    all(not(debug_assertions), target_os = "windows"),
    windows_subsystem = "windows"
)]

mod commands;
mod menu;
mod state;
mod tray;
mod backend;
mod logging;
mod system_check;
mod blender;
mod blender;

use state::AppState;
use backend::BackendManager;
use tauri::Manager;
use tracing::{info, warn, error};
use std::sync::Arc;

fn main() {
    // We'll initialize logging after we get app data directory
    // For now, use basic logging
    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::from_default_env()
                .add_directive("ventex_desktop=info".parse().unwrap())
                .add_directive("ventex_core=info".parse().unwrap()),
        )
        .init();

    info!("Starting VENTEX AI Desktop v{}", env!("CARGO_PKG_VERSION"));

    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_os::init())
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_stronghold::Builder::new(|_| {}).build())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .setup(|app| {
            info!("Setting up application...");

            // Get app data directory for backend and logs
            // In Tauri v2, we use app.handle().path() or the path plugin
            let app_data_dir = app.handle()
                .path()
                .app_data_dir()
                .map_err(|e| format!("Failed to get app data dir: {}", e))?;
            
            // Ensure directory exists
            std::fs::create_dir_all(&app_data_dir).map_err(|e| format!("Failed to create app data dir: {}", e))?;

            // Initialize file logging now that we have app data directory
            if let Err(e) = logging::setup_logging(&app_data_dir) {
                eprintln!("Warning: Failed to setup file logging: {}", e);
                // Continue anyway - console logging still works
            }

            // Initialize backend manager with proper path resolution
            // Backend will be in app_data_dir/backend in production (extracted by installer)
            // or in workspace in development
            let backend_manager = Arc::new(BackendManager::new(app_data_dir.clone()));
            
            // Try to start backend in background with retry logic
            let backend_manager_clone = backend_manager.clone();
            let app_handle = app.handle().clone();
            std::thread::spawn(move || {
                // Retry backend startup up to 3 times with exponential backoff
                let mut retry_count = 0;
                let max_retries = 3;
                
                while retry_count < max_retries {
                    match backend_manager_clone.start() {
                        Ok(_) => {
                            info!("Backend started successfully");
                            let _ = app_handle.emit("backend-ready", ());
                            break;
                        }
                        Err(e) => {
                            retry_count += 1;
                            if retry_count < max_retries {
                                warn!("Failed to start backend (attempt {}/{}): {}, retrying...", 
                                    retry_count, max_retries, e);
                                std::thread::sleep(std::time::Duration::from_secs(2_u64.pow(retry_count)));
                            } else {
                                error!("Failed to start backend after {} attempts: {}", max_retries, e);
                                let _ = app_handle.emit("backend-error", e);
                            }
                        }
                    }
                }
            });

            // Store backend manager in app state (can be accessed via commands if needed)
            // For now, we'll manage it globally

            // Initialize app state
            let state = AppState::new()?;
            app.manage(state);

            // Setup menu
            let menu = menu::create_menu(app.handle())?;
            app.set_menu(menu)?;

            // Setup tray
            tray::setup_tray(app.handle())?;

            // Start autosave timer
            let app_handle = app.handle().clone();
            std::thread::spawn(move || {
                loop {
                    std::thread::sleep(std::time::Duration::from_secs(30));
                    let _ = app_handle.emit("autosave-tick", ());
                }
            });

            // Register cleanup on app close
            // Tauri v2 uses window close event or app lifecycle events
            let backend_manager_cleanup = backend_manager.clone();
            app.handle().listen_any("tauri://close-requested", move |_| {
                info!("Application closing, stopping backend...");
                backend_manager_cleanup.stop();
            });

            info!("Application setup complete");
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::get_system_info,
            commands::get_license_status,
            commands::activate_license,
            commands::start_trial,
            commands::new_project,
            commands::open_project,
            commands::save_project,
            commands::save_project_as,
            commands::generate_3d,
            commands::export_to_blender,
            commands::get_generation_progress,
            commands::cancel_generation,
            system_check::get_system_check,
            blender::detect_blender_command,
            blender::export_to_blender_command,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
