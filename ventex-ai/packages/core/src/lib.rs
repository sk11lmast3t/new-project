pub mod license;
pub mod project;
pub mod pipeline;
pub mod utils;

pub use license::{LicenseManager, License, LicensePlan};
pub use project::{ProjectManager, Project, ProjectAsset, ProjectMetadata};
pub use pipeline::{GenerationPipeline, InferenceEngine};

pub const VERSION: &str = env!("CARGO_PKG_VERSION");




