//! Application state management

use std::sync::Mutex;
use ventex_core::{GenerationPipeline, InferenceEngine, LicenseManager, ProjectManager};

/// Shared application state
pub struct AppState {
    pub license_manager: Mutex<LicenseManager>,
    pub project_manager: Mutex<ProjectManager>,
    pub pipeline: Mutex<GenerationPipeline>,
}

impl AppState {
    /// Create new application state
    pub fn new() -> Result<Self, Box<dyn std::error::Error>> {
        Ok(Self {
            license_manager: Mutex::new(LicenseManager::new()?),
            project_manager: Mutex::new(ProjectManager::new()),
            pipeline: Mutex::new(GenerationPipeline::new(InferenceEngine::new()?)),
        })
    }
}
