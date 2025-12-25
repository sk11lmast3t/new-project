//! Blender integration and detection
//!
//! Provides functionality to detect Blender installation and export assets.

use std::path::{Path, PathBuf};
use serde::{Deserialize, Serialize};
use tracing::{info, warn};

#[derive(Debug, Serialize, Deserialize)]
pub struct BlenderInfo {
    pub installed: bool,
    pub version: Option<String>,
    pub executable_path: Option<String>,
}

#[derive(Debug)]
pub enum BlenderError {
    NotFound,
    InvalidVersion,
    ExecutionFailed(String),
}

impl std::fmt::Display for BlenderError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            BlenderError::NotFound => write!(f, "Blender not found"),
            BlenderError::InvalidVersion => write!(f, "Invalid Blender version"),
            BlenderError::ExecutionFailed(msg) => write!(f, "Blender execution failed: {}", msg),
        }
    }
}

impl std::error::Error for BlenderError {}

/// Detect Blender installation on the system
pub fn detect_blender() -> Result<BlenderInfo, BlenderError> {
    // Common Blender installation paths
    let possible_paths = if cfg!(target_os = "windows") {
        vec![
            PathBuf::from("C:\\Program Files\\Blender Foundation\\Blender"),
            PathBuf::from("C:\\Program Files (x86)\\Blender Foundation\\Blender"),
            PathBuf::from(std::env::var("LOCALAPPDATA").unwrap_or_default())
                .join("Programs\\Blender Foundation\\Blender"),
        ]
    } else if cfg!(target_os = "macos") {
        vec![
            PathBuf::from("/Applications/Blender.app/Contents/MacOS/blender"),
            PathBuf::from("/usr/local/bin/blender"),
            PathBuf::from("/opt/homebrew/bin/blender"),
        ]
    } else {
        // Linux
        vec![
            PathBuf::from("/usr/bin/blender"),
            PathBuf::from("/usr/local/bin/blender"),
            PathBuf::from(std::env::var("HOME").unwrap_or_default())
                .join(".local/bin/blender"),
        ]
    };

    // Also check PATH
    let path_blender = std::process::Command::new("blender")
        .arg("--version")
        .output();

    // Try to find Blender executable
    for path in &possible_paths {
        let executable = if cfg!(target_os = "windows") {
            path.join("blender.exe")
        } else if cfg!(target_os = "macos") {
            path.clone()
        } else {
            path.join("blender")
        };

        if executable.exists() {
            if let Ok(version) = get_blender_version(&executable) {
                info!("Found Blender at: {} (version: {})", executable.display(), version);
                return Ok(BlenderInfo {
                    installed: true,
                    version: Some(version),
                    executable_path: Some(executable.to_string_lossy().to_string()),
                });
            }
        }
    }

    // Check if blender is in PATH
    if let Ok(output) = path_blender {
        if output.status.success() {
            let version = String::from_utf8_lossy(&output.stdout)
                .lines()
                .next()
                .unwrap_or("")
                .to_string();
            
            return Ok(BlenderInfo {
                installed: true,
                version: Some(version),
                executable_path: Some("blender".to_string()),
            });
        }
    }

    warn!("Blender not found on system");
    Ok(BlenderInfo {
        installed: false,
        version: None,
        executable_path: None,
    })
}

fn get_blender_version(executable: &Path) -> Result<String, BlenderError> {
    let output = std::process::Command::new(executable)
        .arg("--version")
        .output()
        .map_err(|e| BlenderError::ExecutionFailed(e.to_string()))?;

    if !output.status.success() {
        return Err(BlenderError::ExecutionFailed(
            "Failed to get Blender version".to_string(),
        ));
    }

    let version_str = String::from_utf8_lossy(&output.stdout);
    // Parse version from output like "Blender 3.6.0"
    if let Some(line) = version_str.lines().next() {
        if let Some(version) = line.split_whitespace().nth(1) {
            return Ok(version.to_string());
        }
    }

    Err(BlenderError::InvalidVersion)
}

/// Export assets to Blender with automatic import
pub fn export_to_blender(
    blender_path: &str,
    glb_files: &[PathBuf],
    output_script: &Path,
) -> Result<(), BlenderError> {
    // Create Python script for Blender import
    let script_content = format!(
        r#"
import bpy
import sys
import json

# Clear existing mesh objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Import GLB files
glb_files = {}
for glb_path in glb_files:
    try:
        bpy.ops.import_scene.gltf(filepath=glb_path)
        print(f"Imported: {{glb_path}}")
    except Exception as e:
        print(f"Error importing {{glb_path}}: {{e}}")

# Set up basic scene
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.world.use_nodes = True

# Add basic lighting
bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
bpy.ops.object.light_add(type='AREA', location=(-5, -5, 5))

print("Import complete")
"#,
        glb_files = serde_json::to_string(
            &glb_files
                .iter()
                .map(|p| p.to_string_lossy().to_string())
                .collect::<Vec<_>>()
        )
        .unwrap_or_default()
    );

    std::fs::write(output_script, script_content)
        .map_err(|e| BlenderError::ExecutionFailed(format!("Failed to write script: {}", e)))?;

    // Execute Blender with script
    let status = std::process::Command::new(blender_path)
        .arg("--background")
        .arg("--python")
        .arg(output_script)
        .status()
        .map_err(|e| BlenderError::ExecutionFailed(e.to_string()))?;

    if !status.success() {
        return Err(BlenderError::ExecutionFailed(
            "Blender script execution failed".to_string(),
        ));
    }

    Ok(())
}

#[tauri::command]
pub async fn detect_blender_command() -> Result<BlenderInfo, String> {
    detect_blender().map_err(|e| e.to_string())
}

#[tauri::command]
pub async fn export_to_blender_command(
    blender_path: String,
    glb_files: Vec<String>,
    script_path: String,
) -> Result<(), String> {
    let glb_paths: Vec<PathBuf> = glb_files.iter().map(PathBuf::from).collect();
    export_to_blender(
        &blender_path,
        &glb_paths,
        Path::new(&script_path),
    )
    .map_err(|e| e.to_string())
}
