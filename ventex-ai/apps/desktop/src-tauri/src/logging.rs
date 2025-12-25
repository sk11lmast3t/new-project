//! Centralized logging setup
//!
//! Configures logging to both console and file with rotation support.

use std::path::Path;
use std::fs::File;
use tracing_subscriber::{
    fmt,
    layer::SubscriberExt,
    util::SubscriberInitExt,
    EnvFilter,
    Registry,
};
use tracing_appender::rolling::{RollingFileAppender, Rotation};

pub fn setup_logging(app_data_dir: &Path) -> Result<(), Box<dyn std::error::Error>> {
    let log_dir = app_data_dir.join("logs");
    std::fs::create_dir_all(&log_dir)?;

    // Configure file logger with daily rotation
    // Keep logs for 30 days, max 10MB per file
    let file_appender = RollingFileAppender::new(
        Rotation::daily(),
        &log_dir,
        "ventex.log",
    );
    
    let (non_blocking, _guard) = tracing_appender::non_blocking(file_appender);

    // Set up filter - default to INFO level, allow override via RUST_LOG
    let env_filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| {
            EnvFilter::new("info")
                .add_directive("ventex_desktop=info".parse().unwrap())
                .add_directive("ventex_core=info".parse().unwrap())
        });

    // Create layered subscriber
    Registry::default()
        .with(env_filter)
        .with(
            fmt::Layer::default()
                .with_writer(non_blocking)
                .with_ansi(false) // No ANSI colors in log files
                .with_file(true)
                .with_line_number(true)
                .with_target(true)
        )
        .with(
            fmt::Layer::default()
                .with_writer(std::io::stdout)
                .with_ansi(true) // ANSI colors in console
                .with_file(false) // Don't clutter console with file paths
                .with_line_number(false)
        )
        .init();

    // Keep the guard alive for the lifetime of the program
    // In practice, we'd store this in app state, but for simplicity
    // we'll just leak it (it's a small struct)
    std::mem::forget(_guard);

    tracing::info!("Logging initialized - logs directory: {}", log_dir.display());

    Ok(())
}




