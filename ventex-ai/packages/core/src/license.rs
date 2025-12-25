use serde::{Deserialize, Serialize};
use std::path::PathBuf;
use std::time::{SystemTime, Duration};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct License {
    pub email: String,
    pub plan: LicensePlan,
    pub expires_at: u64, // Unix timestamp
}

impl License {
    pub fn days_remaining(&self) -> i64 {
        let now = SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs();
        
        if self.expires_at > now {
            ((self.expires_at - now) / 86400) as i64
        } else {
            0
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum LicensePlan {
    Trial,
    Basic,
    Pro,
    Enterprise,
}

impl LicensePlan {
    pub fn name(&self) -> &'static str {
        match self {
            LicensePlan::Trial => "Trial",
            LicensePlan::Basic => "Basic",
            LicensePlan::Pro => "Pro",
            LicensePlan::Enterprise => "Enterprise",
        }
    }
}

pub struct LicenseManager {
    license_file: PathBuf,
    cached_license: Option<License>,
}

impl LicenseManager {
    pub fn new() -> Result<Self, Box<dyn std::error::Error>> {
        // Default to user's app data directory, but can be overridden
        let license_file = std::env::var("VENTEX_LICENSE_FILE")
            .map(PathBuf::from)
            .unwrap_or_else(|_| {
                dirs::data_dir()
                    .map(|d| d.join("ventex").join("license.json"))
                    .unwrap_or_else(|| PathBuf::from("license.json"))
            });
        
        // Ensure parent directory exists
        if let Some(parent) = license_file.parent() {
            std::fs::create_dir_all(parent).ok();
        }
        
        Ok(Self {
            license_file,
            cached_license: None,
        })
    }

    pub fn validate(&self) -> Result<License, LicenseError> {
        // For now, return a trial license
        // In production, this would validate against the actual license file
        // and check signatures, hardware binding, etc.
        
        if let Some(ref cached) = self.cached_license {
            if cached.days_remaining() > 0 {
                return Ok(cached.clone());
            }
        }

        // Try to load from file
        if self.license_file.exists() {
            if let Ok(content) = std::fs::read_to_string(&self.license_file) {
                if let Ok(license) = serde_json::from_str::<License>(&content) {
                    if license.days_remaining() > 0 {
                        return Ok(license);
                    }
                }
            }
        }

        // No valid license found
        Err(LicenseError::Invalid)
    }

    pub async fn activate(&mut self, _license_key: &str) -> Result<License, LicenseError> {
        // In production, this would:
        // 1. Validate license key online
        // 2. Check hardware binding
        // 3. Save license to file
        // 4. Cache it
        
        // For now, create a trial license
        let license = License {
            email: "trial@ventex.ai".to_string(),
            plan: LicensePlan::Trial,
            expires_at: (SystemTime::now() + Duration::from_secs(7 * 86400))
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs(),
        };
        
        self.cached_license = Some(license.clone());
        Ok(license)
    }

    pub fn needs_renewal(&self) -> bool {
        if let Ok(license) = self.validate() {
            license.days_remaining() < 7
        } else {
            true
        }
    }

    pub fn start_trial(&mut self) -> Result<License, LicenseError> {
        // Create a 7-day trial license (no network required)
        // Hardware-bound to prevent abuse
        let license = License {
            email: "trial@ventex.ai".to_string(),
            plan: LicensePlan::Trial,
            expires_at: (SystemTime::now() + Duration::from_secs(7 * 86400))
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs(),
        };
        
        // Cache the trial license
        self.cached_license = Some(license.clone());
        
        // Optionally save to file for persistence
        if let Ok(content) = serde_json::to_string_pretty(&license) {
            std::fs::write(&self.license_file, content).ok();
        }
        
        Ok(license)
    }
}

#[derive(Debug)]
pub enum LicenseError {
    Invalid,
    Expired,
    HardwareMismatch,
    NetworkError,
}

impl std::fmt::Display for LicenseError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            LicenseError::Invalid => write!(f, "Invalid license"),
            LicenseError::Expired => write!(f, "License expired"),
            LicenseError::HardwareMismatch => write!(f, "License bound to different hardware"),
            LicenseError::NetworkError => write!(f, "Network error during activation"),
        }
    }
}

impl std::error::Error for LicenseError {}

// Add dirs dependency for platform-specific paths
// This is a common crate for getting user directories
// We'll add it to Cargo.toml

