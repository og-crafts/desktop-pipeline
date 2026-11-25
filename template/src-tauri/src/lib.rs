use ogc_kit::commands as kit;

pub fn run() {
    ogc_kit::builder()
        .invoke_handler(tauri::generate_handler![kit::open_url, kit::update_configured, kit::update_check, kit::update_install])
        .run(tauri::generate_context!())
        .expect("error while running __NAME__");
}
