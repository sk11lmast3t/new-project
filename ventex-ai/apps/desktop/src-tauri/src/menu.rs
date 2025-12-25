//! Application menu

use tauri::{
    menu::{Menu, MenuItemKind, Submenu},
    AppHandle, Manager,
};
use tracing::info;

/// Create the application menu
pub fn create_menu(app: &AppHandle) -> Result<Menu<tauri::Wry>, tauri::Error> {
    let menu = Menu::with_items(
        app,
        &[
            // File menu
            &Submenu::with_items(
                app,
                "File",
                true,
                &[
                    &tauri::menu::MenuItem::with_id(app, "new", "New Project", true, Some("CmdOrCtrl+N"))?,
                    &tauri::menu::MenuItem::with_id(app, "open", "Open Project...", true, Some("CmdOrCtrl+O"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "save", "Save", true, Some("CmdOrCtrl+S"))?,
                    &tauri::menu::MenuItem::with_id(app, "save_as", "Save As...", true, Some("CmdOrCtrl+Shift+S"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "export_blender", "Export to Blender...", true, Some("CmdOrCtrl+E"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::PredefinedMenuItem::quit(app, Some("Exit"))?,
                ],
            )?,
            // Edit menu
            &Submenu::with_items(
                app,
                "Edit",
                true,
                &[
                    &tauri::menu::PredefinedMenuItem::undo(app, None)?,
                    &tauri::menu::PredefinedMenuItem::redo(app, None)?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::PredefinedMenuItem::cut(app, None)?,
                    &tauri::menu::PredefinedMenuItem::copy(app, None)?,
                    &tauri::menu::PredefinedMenuItem::paste(app, None)?,
                    &tauri::menu::PredefinedMenuItem::select_all(app, None)?,
                ],
            )?,
            // View menu
            &Submenu::with_items(
                app,
                "View",
                true,
                &[
                    &tauri::menu::MenuItem::with_id(app, "toggle_sidebar", "Toggle Sidebar", true, Some("CmdOrCtrl+B"))?,
                    &tauri::menu::MenuItem::with_id(app, "toggle_3d", "Toggle 3D Viewport", true, Some("CmdOrCtrl+3"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "reset_camera", "Reset Camera", true, Some("Home"))?,
                    &tauri::menu::MenuItem::with_id(app, "focus_selected", "Focus Selected", true, Some("F"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::PredefinedMenuItem::fullscreen(app, None)?,
                ],
            )?,
            // Generate menu
            &Submenu::with_items(
                app,
                "Generate",
                true,
                &[
                    &tauri::menu::MenuItem::with_id(app, "generate", "Generate 3D from Prompt", true, Some("CmdOrCtrl+G"))?,
                    &tauri::menu::MenuItem::with_id(app, "regenerate", "Regenerate Selected", true, Some("CmdOrCtrl+R"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "cancel_generation", "Cancel Generation", true, Some("Escape"))?,
                ],
            )?,
            // Help menu
            &Submenu::with_items(
                app,
                "Help",
                true,
                &[
                    &tauri::menu::MenuItem::with_id(app, "documentation", "Documentation", true, None::<&str>)?,
                    &tauri::menu::MenuItem::with_id(app, "keyboard_shortcuts", "Keyboard Shortcuts", true, Some("CmdOrCtrl+/"))?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "check_updates", "Check for Updates...", true, None::<&str>)?,
                    &tauri::menu::PredefinedMenuItem::separator(app)?,
                    &tauri::menu::MenuItem::with_id(app, "about", "About VENTEX AI", true, None::<&str>)?,
                ],
            )?,
        ],
    )?;

    // Handle menu events
    app.on_menu_event(|app, event| {
        let id = event.id().as_ref();
        info!("Menu event: {}", id);

        match id {
            "new" => {
                let _ = app.emit("menu-new-project", ());
            }
            "open" => {
                let _ = app.emit("menu-open-project", ());
            }
            "save" => {
                let _ = app.emit("menu-save-project", ());
            }
            "save_as" => {
                let _ = app.emit("menu-save-project-as", ());
            }
            "export_blender" => {
                let _ = app.emit("menu-export-blender", ());
            }
            "generate" => {
                let _ = app.emit("menu-generate", ());
            }
            "regenerate" => {
                let _ = app.emit("menu-regenerate", ());
            }
            "cancel_generation" => {
                let _ = app.emit("menu-cancel-generation", ());
            }
            "toggle_sidebar" => {
                let _ = app.emit("menu-toggle-sidebar", ());
            }
            "toggle_3d" => {
                let _ = app.emit("menu-toggle-3d", ());
            }
            "reset_camera" => {
                let _ = app.emit("menu-reset-camera", ());
            }
            "focus_selected" => {
                let _ = app.emit("menu-focus-selected", ());
            }
            "documentation" => {
                let _ = tauri_plugin_shell::ShellExt::shell(app)
                    .open("https://docs.ventex.ai", None);
            }
            "keyboard_shortcuts" => {
                let _ = app.emit("menu-keyboard-shortcuts", ());
            }
            "check_updates" => {
                let _ = app.emit("menu-check-updates", ());
            }
            "about" => {
                let _ = app.emit("menu-about", ());
            }
            _ => {}
        }
    });

    Ok(menu)
}
