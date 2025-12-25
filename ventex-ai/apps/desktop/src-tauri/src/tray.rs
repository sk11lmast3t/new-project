//! System tray

use tauri::{
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
    AppHandle, Manager,
};
use tracing::info;

/// Setup the system tray
pub fn setup_tray(app: &AppHandle) -> Result<(), tauri::Error> {
    let tray_menu = tauri::menu::Menu::with_items(
        app,
        &[
            &tauri::menu::MenuItem::with_id(app, "show", "Show VENTEX AI", true, None::<&str>)?,
            &tauri::menu::PredefinedMenuItem::separator(app)?,
            &tauri::menu::MenuItem::with_id(app, "new_project", "New Project", true, None::<&str>)?,
            &tauri::menu::MenuItem::with_id(app, "open_recent", "Open Recent", true, None::<&str>)?,
            &tauri::menu::PredefinedMenuItem::separator(app)?,
            &tauri::menu::PredefinedMenuItem::quit(app, Some("Quit"))?,
        ],
    )?;

    let tray = TrayIconBuilder::new()
        .menu(&tray_menu)
        .tooltip("VENTEX AI - Ready")
        .on_menu_event(|app, event| {
            let id = event.id().as_ref();
            info!("Tray menu event: {}", id);

            match id {
                "show" => {
                    if let Some(window) = app.get_webview_window("main") {
                        let _ = window.show();
                        let _ = window.set_focus();
                    }
                }
                "new_project" => {
                    let _ = app.emit("menu-new-project", ());
                }
                "open_recent" => {
                    let _ = app.emit("menu-open-recent", ());
                }
                _ => {}
            }
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                if let Some(window) = tray.app_handle().get_webview_window("main") {
                    let _ = window.show();
                    let _ = window.set_focus();
                }
            }
        })
        .build(app)?;

    // Store tray handle
    app.manage(tray);

    Ok(())
}
