use serde::{Deserialize, Serialize};
use std::path::{Path, PathBuf};
use std::collections::HashMap;
use crate::utils;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProjectAsset {
    pub id: String,
    pub name: String,
    pub prompt: String,
    pub mesh_data: Vec<u8>,
    pub texture_data: Option<Vec<u8>>,
    pub position: [f32; 3],
    pub rotation: [f32; 4],
    pub scale: [f32; 3],
    pub created_at: u64,
    pub modified_at: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProjectMetadata {
    pub name: String,
    pub created_at: u64,
    pub modified_at: u64,
    pub version: String,
}

#[derive(Debug, Clone)]
pub struct Project {
    pub metadata: ProjectMetadata,
    pub assets: Vec<ProjectAsset>,
    pub file_path: Option<PathBuf>,
}

impl Project {
    pub fn new(name: String) -> Self {
        let now = utils::now_secs();
        Self {
            metadata: ProjectMetadata {
                name,
                created_at: now,
                modified_at: now,
                version: "1.0".to_string(),
            },
            assets: Vec::new(),
            file_path: None,
        }
    }

    pub fn add_asset(&mut self, asset: ProjectAsset) {
        self.assets.push(asset);
        self.metadata.modified_at = utils::now_secs();
    }
}

pub struct ProjectManager {
    current_project: Option<Project>,
    projects_dir: PathBuf,
}

impl ProjectManager {
    pub fn new() -> Self {
        let projects_dir = std::env::var("VENTEX_PROJECTS_DIR")
            .map(PathBuf::from)
            .unwrap_or_else(|_| {
                dirs::document_dir()
                    .unwrap_or_else(|| PathBuf::from("."))
                    .join("Ventex")
                    .join("Projects")
            });
        
        // Ensure directory exists
        std::fs::create_dir_all(&projects_dir).ok();
        
        Self {
            current_project: None,
            projects_dir,
        }
    }

    pub fn new_project(&mut self, name: &str) {
        self.current_project = Some(Project::new(name.to_string()));
    }

    pub fn current_mut(&mut self) -> Option<&mut Project> {
        self.current_project.as_mut()
    }

    pub fn load(&mut self, path: PathBuf) -> Result<Project, Box<dyn std::error::Error>> {
        let content = std::fs::read_to_string(&path)?;
        let project: Project = serde_json::from_str(&content)?;
        self.current_project = Some(project.clone());
        Ok(project)
    }

    pub fn save(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        if let Some(ref mut project) = self.current_project {
            let path = project.file_path.clone()
                .unwrap_or_else(|| {
                    self.projects_dir.join(format!("{}.ventex", project.metadata.name))
                });
            
            project.file_path = Some(path.clone());
            project.metadata.modified_at = utils::now_secs();
            
            let content = serde_json::to_string_pretty(project)?;
            std::fs::write(&path, content)?;
        }
        Ok(())
    }

    pub fn save_as(&mut self, path: PathBuf) -> Result<(), Box<dyn std::error::Error>> {
        if let Some(ref mut project) = self.current_project {
            project.file_path = Some(path.clone());
            project.metadata.modified_at = utils::now_secs();
            
            let content = serde_json::to_string_pretty(project)?;
            std::fs::write(&path, content)?;
        }
        Ok(())
    }

    pub fn export_to_blender(&self, output_dir: PathBuf) -> Result<Vec<PathBuf>, Box<dyn std::error::Error>> {
        std::fs::create_dir_all(&output_dir)?;
        
        let mut exported_paths = Vec::new();
        
        if let Some(ref project) = self.current_project {
            for asset in &project.assets {
                let glb_path = output_dir.join(format!("{}.glb", asset.id));
                std::fs::write(&glb_path, &asset.mesh_data)?;
                exported_paths.push(glb_path);
            }
        }
        
        Ok(exported_paths)
    }
}

// Implement Serialize/Deserialize for Project
impl Serialize for Project {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: serde::Serializer,
    {
        use serde::ser::SerializeStruct;
        let mut state = serializer.serialize_struct("Project", 3)?;
        state.serialize_field("metadata", &self.metadata)?;
        state.serialize_field("assets", &self.assets)?;
        state.end()
    }
}

impl<'de> Deserialize<'de> for Project {
    fn deserialize<D>(deserializer: D) -> Result<Self, D::Error>
    where
        D: serde::Deserializer<'de>,
    {
        #[derive(Deserialize)]
        struct ProjectHelper {
            metadata: ProjectMetadata,
            assets: Vec<ProjectAsset>,
        }
        
        let helper = ProjectHelper::deserialize(deserializer)?;
        Ok(Project {
            metadata: helper.metadata,
            assets: helper.assets,
            file_path: None,
        })
    }
}




