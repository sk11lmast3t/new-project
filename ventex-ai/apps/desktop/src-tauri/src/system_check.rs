//! System check and validation
//!
//! Validates system requirements and provides diagnostic information.

use serde::Serialize;
use nvml_wrapper::Nvml;

#[derive(Debug, Serialize)]
pub struct SystemCheck {
    pub gpu_available: bool,
    pub gpu_name: Option<String>,
    pub vram_mb: Option<u64>,
    pub min_vram_met: bool,
    pub python_available: bool,
    pub backend_resources_present: bool,
}

const MIN_VRAM_MB: u64 = 8192; // 8GB minimum, 16GB recommended

pub fn check_system() -> SystemCheck {
    let (gpu_available, gpu_name, vram_mb) = check_gpu();
    let min_vram_met = vram_mb.map(|v| v >= MIN_VRAM_MB).unwrap_or(false);
    let python_available = check_python();
    let backend_resources_present = true; // Would check for backend files in production

    SystemCheck {
        gpu_available,
        gpu_name,
        vram_mb,
        min_vram_met,
        python_available,
        backend_resources_present,
    }
}

fn check_gpu() -> (bool, Option<String>, Option<u64>) {
    match Nvml::new() {
        Ok(nvml) => {
            match nvml.device_by_index(0) {
                Ok(device) => {
                    let name = device.name().ok();
                    let vram = device
                        .memory_info()
                        .map(|m| m.total / (1024 * 1024))
                        .ok();
                    (true, name, vram)
                }
                Err(_) => (false, None, None),
            }
        }
        Err(_) => (false, None, None),
    }
}

fn check_python() -> bool {
    // Check if Python is available in PATH
    std::process::Command::new("python")
        .arg("--version")
        .output()
        .is_ok()
        || std::process::Command::new("python3")
            .arg("--version")
            .output()
            .is_ok()
}

#[tauri::command]
pub fn get_system_check() -> SystemCheck {
    check_system()
}




