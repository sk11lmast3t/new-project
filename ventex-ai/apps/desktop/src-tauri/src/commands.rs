//! Tauri command handlers

use crate::state::AppState;
use serde::{Deserialize, Serialize};
use tauri::State;
use tracing::{info, warn};
use nvml_wrapper::Nvml;
use sysinfo::{System, SystemExt};

/// System information response
#[derive(Debug, Serialize)]
pub struct SystemInfo {
    pub os: String,
    pub arch: String,
    pub gpu_name: String,
    pub gpu_memory_mb: u64,
    pub system_memory_mb: u64,
    pub app_version: String,
    pub core_version: String,
}

/// License status response
#[derive(Debug, Serialize)]
pub struct LicenseStatus {
    pub is_valid: bool,
    pub plan: String,
    pub days_remaining: i64,
    pub email: String,
    pub needs_activation: bool,
    pub needs_renewal: bool,
}

/// Generation request from frontend
#[derive(Debug, Deserialize)]
pub struct GenerateRequest {
    pub prompt: String,
    pub reference_images: Vec<String>,
    pub quality: f32,
    pub generate_textures: bool,
    pub texture_resolution: u32,
}

/// Generation progress
#[derive(Debug, Serialize)]
pub struct GenerationProgress {
    pub stage: String,
    pub progress: f32,
    pub message: String,
    pub is_complete: bool,
    pub is_error: bool,
}

/// Generation result
#[derive(Debug, Serialize)]
pub struct GenerationResult {
    pub success: bool,
    pub asset_id: Option<String>,
    pub generation_time_ms: u64,
    pub error: Option<String>,
}

#[tauri::command]
pub async fn get_system_info() -> Result<SystemInfo, String> {
    info!("Getting system info");

    let mut sys = System::new();
    sys.refresh_memory();
    let system_memory_mb = (sys.total_memory() / 1024) as u64;

    let (gpu_name, gpu_memory_mb) = match Nvml::new() {
        Ok(nvml) => {
            match nvml.device_by_index(0) {
                Ok(device) => {
                    let name = device.name().unwrap_or_else(|_| "Unknown GPU".to_string());
                    let mem = device.memory_info().map(|m| m.total / (1024 * 1024)).unwrap_or(0);
                    (name, mem as u64)
                }
                Err(_) => ("Unknown GPU".to_string(), 0u64),
            }
        }
        Err(_) => ("Unknown GPU".to_string(), 0u64),
    };

    Ok(SystemInfo {
        os: std::env::consts::OS.to_string(),
        arch: std::env::consts::ARCH.to_string(),
        gpu_name,
        gpu_memory_mb,
        system_memory_mb,
        app_version: env!("CARGO_PKG_VERSION").to_string(),
        core_version: ventex_core::VERSION.to_string(),
    })
}

#[derive(Debug, Deserialize)]
struct ApiProgress {
    stage: String,
    progress: f32,
    message: String,
    is_complete: bool,
    is_error: bool,
}

#[derive(Debug, Deserialize)]
struct ApiLicenseStatus {
    is_valid: bool,
    offline: Option<bool>,
    grace_until: Option<String>,
    error: Option<String>,
    email: String,
    plan: String,
    expiry: String,
}

#[tauri::command]
pub async fn get_license_status(state: State<'_, AppState>) -> Result<LicenseStatus, String> {
    info!("Getting license status (local)");

    // Use local license manager - NO HTTP CALLS
    let license_manager = state.license_manager.lock().map_err(|e| e.to_string())?;

    match license_manager.validate() {
        Ok(license) => Ok(LicenseStatus {
            is_valid: true,
            plan: license.plan.name().to_string(),
            days_remaining: license.days_remaining(),
            email: license.email.clone(),
            needs_activation: false,
            needs_renewal: license_manager.needs_renewal(),
        }),
        Err(_) => Ok(LicenseStatus {
            is_valid: false,
            plan: "None".to_string(),
            days_remaining: 0,
            email: String::new(),
            needs_activation: true,
            needs_renewal: false,
        }),
    }
}

#[tauri::command]
pub async fn activate_license(
    state: State<'_, AppState>,
    license_key: String,
) -> Result<LicenseStatus, String> {
    info!("Activating license: {}...", &license_key[..8.min(license_key.len())]);

    let mut license_manager = state.license_manager.lock().map_err(|e| e.to_string())?;
    let license = license_manager
        .activate(&license_key)
        .await
        .map_err(|e| e.to_string())?;

    Ok(LicenseStatus {
        is_valid: true,
        plan: license.plan.name().to_string(),
        days_remaining: license.days_remaining(),
        email: license.email,
        needs_activation: false,
        needs_renewal: false,
    })
}

#[tauri::command]
pub async fn start_trial(state: State<'_, AppState>) -> Result<LicenseStatus, String> {
    info!("Starting trial");

    let mut license_manager = state.license_manager.lock().map_err(|e| e.to_string())?;
    let license = license_manager.start_trial().map_err(|e| e.to_string())?;

    Ok(LicenseStatus {
        is_valid: true,
        plan: license.plan.name().to_string(),
        days_remaining: license.days_remaining(),
        email: license.email,
        needs_activation: false,
        needs_renewal: false,
    })
}

#[tauri::command]
pub async fn new_project(state: State<'_, AppState>, name: String) -> Result<String, String> {
    info!("Creating new project: {}", name);

    let mut project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    project_manager.new_project(&name);

    Ok("Project created".to_string())
}

#[tauri::command]
pub async fn open_project(state: State<'_, AppState>, path: String) -> Result<String, String> {
    info!("Opening project: {}", path);

    let mut project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    let project = project_manager
        .load(path.into())
        .map_err(|e| e.to_string())?;

    Ok(serde_json::to_string(&project.metadata).map_err(|e| e.to_string())?)
}

#[tauri::command]
pub async fn save_project(state: State<'_, AppState>) -> Result<String, String> {
    info!("Saving project");

    let mut project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    project_manager.save().map_err(|e| e.to_string())?;

    Ok("Project saved".to_string())
}

#[tauri::command]
pub async fn save_project_as(state: State<'_, AppState>, path: String) -> Result<String, String> {
    info!("Saving project as: {}", path);

    let mut project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    project_manager
        .save_as(path.into())
        .map_err(|e| e.to_string())?;

    Ok("Project saved".to_string())
}

#[derive(Debug, Deserialize)]
struct PipelineResponse {
    success: bool,
    prompt: String,
    image_path: String,
    model_path: String,
}

#[derive(Debug, Serialize)]
struct PipelineRequest {
    prompt: String,
    quality: f32,
    generate_textures: bool,
}

#[tauri::command]
pub async fn generate_3d(
    state: State<'_, AppState>,
    request: GenerateRequest,
) -> Result<GenerationResult, String> {
    info!("Starting 3D generation (local): {}", request.prompt);

    let start = std::time::Instant::now();

    // Validate inputs
    if request.prompt.trim().is_empty() {
        return Ok(GenerationResult {
            success: false,
            asset_id: None,
            generation_time_ms: start.elapsed().as_millis() as u64,
            error: Some("Prompt cannot be empty".to_string()),
        });
    }

    if request.quality < 0.0 || request.quality > 1.0 {
        return Ok(GenerationResult {
            success: false,
            asset_id: None,
            generation_time_ms: start.elapsed().as_millis() as u64,
            error: Some("Quality must be between 0.0 and 1.0".to_string()),
        });
    }

    // TODO: Call local inference pipeline instead of HTTP
    // For now, return placeholder result
    let asset_id = ventex_core::utils::generate_id();

    // Add to project
    let mut project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    if let Some(project) = project_manager.current_mut() {
        project.add_asset(ventex_core::project::ProjectAsset {
            id: asset_id.clone(),
            name: request.prompt.chars().take(32).collect(),
            prompt: request.prompt,
            mesh_data: vec![], // Will be populated by inference
            texture_data: None,
            position: [0.0, 0.0, 0.0],
            rotation: [0.0, 0.0, 0.0, 1.0],
            scale: [1.0, 1.0, 1.0],
            created_at: ventex_core::utils::now_secs(),
            modified_at: ventex_core::utils::now_secs(),
        });
    }

    Ok(GenerationResult {
        success: true,
        asset_id: Some(asset_id),
        generation_time_ms: start.elapsed().as_millis() as u64,
        error: None,
    })
}

#[derive(Debug, Serialize)]
pub struct BlenderExportResult {
    pub success: bool,
    pub message: String,
    pub blender_launched: bool,
}

#[tauri::command]
pub async fn export_to_blender(
    state: State<'_, AppState>,
    output_dir: String,
) -> Result<BlenderExportResult, String> {
    info!("Exporting to Blender: {}", output_dir);

    use crate::blender;

    // 1. Detect Blender
    let blender_info = blender::detect_blender()
        .map_err(|e| format!("Failed to detect Blender: {}", e))?;

    if !blender_info.installed {
        return Ok(BlenderExportResult {
            success: false,
            message: "Blender not found. Please install Blender and try again.".to_string(),
            blender_launched: false,
        });
    }

    // 2. Export GLB files
    let project_manager = state.project_manager.lock().map_err(|e| e.to_string())?;
    let glb_paths = project_manager
        .export_to_blender(output_dir.clone().into())
        .map_err(|e| e.to_string())?;

    if glb_paths.is_empty() {
        return Ok(BlenderExportResult {
            success: false,
            message: "No assets to export".to_string(),
            blender_launched: false,
        });
    }

    // 3. Create Python script for Blender
    let script_path = std::path::PathBuf::from(&output_dir).join("ventex_import.py");
    let script_content = generate_blender_import_script(&glb_paths);
    std::fs::write(&script_path, script_content)
        .map_err(|e| format!("Failed to create Blender script: {}", e))?;

    // 4. Launch Blender with script
    let blender_exe = blender_info.executable_path
        .ok_or("Blender executable path not found")?;
    let blender_path = std::path::PathBuf::from(&blender_exe);

    match blender::launch_blender_with_script(&blender_path, &script_path, &glb_paths) {
        Ok(_) => Ok(BlenderExportResult {
            success: true,
            message: format!("Exported {} assets to Blender", glb_paths.len()),
            blender_launched: true,
        }),
        Err(e) => Ok(BlenderExportResult {
            success: false,
            message: format!("Failed to launch Blender: {}", e),
            blender_launched: false,
        }),
    }
}

fn generate_blender_import_script(glb_paths: &[std::path::PathBuf]) -> String {
    let mut script = String::from(
        r#"import bpy
import sys
import os

# Clear existing mesh objects (optional)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Import GLB files
"#,
    );

    for (idx, path) in glb_paths.iter().enumerate() {
        let path_str = path.to_string_lossy().replace('\\', "/");
        script.push_str(&format!(
            r#"
# Import asset {}
bpy.ops.import_scene.gltf(filepath=r"{}")
"#,
            idx + 1,
            path_str
        ));
    }

    script.push_str(
        r#"
# Set up scene
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.device = 'GPU' if bpy.context.preferences.addons['cycles'].preferences.has_active_device() else 'CPU'

# Add basic lighting
if not any(obj.type == 'LIGHT' for obj in bpy.context.scene.objects):
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
    bpy.ops.object.light_add(type='AREA', location=(-5, -5, 5))

print("Import complete")
"#,
    );

    script
}

#[tauri::command]
pub async fn detect_blender() -> Result<blender::BlenderInfo, String> {
    blender::detect_blender().map_err(|e| e.to_string())
}

#[derive(Debug, Serialize)]
pub struct GpuInfo {
    pub available: bool,
    pub allocated_gb: f64,
    pub reserved_gb: f64,
    pub max_allocated_gb: f64,
    pub utilization_percent: f64,
}

#[tauri::command]
pub async fn get_gpu_info() -> Result<GpuInfo, String> {
    info!("Getting GPU info (local)");
    
    // Get GPU info directly from NVML - NO HTTP CALLS
    match Nvml::new() {
        Ok(nvml) => {
            match nvml.device_by_index(0) {
                Ok(device) => {
                    let mem_info = device.memory_info().map_err(|e| e.to_string())?;
                    let total_vram_gb = mem_info.total as f64 / (1024.0 * 1024.0 * 1024.0);
                    let allocated_gb = (mem_info.total - mem_info.free) as f64 / (1024.0 * 1024.0 * 1024.0);
                    
                    Ok(GpuInfo {
                        available: true,
                        allocated_gb,
                        reserved_gb: 0.0,
                        max_allocated_gb: total_vram_gb,
                        utilization_percent: (allocated_gb / total_vram_gb * 100.0).min(100.0),
                    })
                }
                Err(_) => Ok(GpuInfo {
                    available: false,
                    allocated_gb: 0.0,
                    reserved_gb: 0.0,
                    max_allocated_gb: 0.0,
                    utilization_percent: 0.0,
                }),
            }
        }
        Err(_) => Ok(GpuInfo {
            available: false,
            allocated_gb: 0.0,
            reserved_gb: 0.0,
            max_allocated_gb: 0.0,
            utilization_percent: 0.0,
        }),
    }
}

#[tauri::command]
pub async fn get_generation_progress(
    _state: State<'_, AppState>,
) -> Result<GenerationProgress, String> {
    info!("Getting generation progress (local)");
    
    // TODO: Get progress from local inference manager
    // For now, return placeholder
    Ok(GenerationProgress {
        stage: "idle".to_string(),
        progress: 0.0,
        message: "No generation in progress".to_string(),
        is_complete: true,
        is_error: false,
    })
}

#[tauri::command]
pub async fn cancel_generation(_state: State<'_, AppState>) -> Result<(), String> {
    info!("Cancelling generation (local)");
    
    // TODO: Cancel local inference
    // For now, just return success
    Ok(())
}
