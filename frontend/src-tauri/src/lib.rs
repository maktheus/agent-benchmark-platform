use serde::{Serialize, Deserialize};

#[tauri::command]
async fn api_get(endpoint: String) -> Result<String, String> {
    let url = format!("http://localhost:8000{}", endpoint);
    let client = reqwest::Client::new();
    
    let response = client
        .get(&url)
        .send()
        .await
        .map_err(|e| e.to_string())?;
    
    response.text().await.map_err(|e| e.to_string())
}

#[tauri::command]
async fn api_post(endpoint: String, body: Option<String>) -> Result<String, String> {
    let url = format!("http://localhost:8000{}", endpoint);
    let client = reqwest::Client::new();
    
    let mut request = client.post(&url).header("Content-Type", "application/json");
    
    if let Some(b) = body {
        request = request.body(b);
    }
    
    let response = request
        .send()
        .await
        .map_err(|e| e.to_string())?;
    
    response.text().await.map_err(|e| e.to_string())
}

#[tauri::command]
async fn api_put(endpoint: String, body: Option<String>) -> Result<String, String> {
    let url = format!("http://localhost:8000{}", endpoint);
    let client = reqwest::Client::new();
    
    let mut request = client.put(&url).header("Content-Type", "application/json");
    
    if let Some(b) = body {
        request = request.body(b);
    }
    
    let response = request
        .send()
        .await
        .map_err(|e| e.to_string())?;
    
    response.text().await.map_err(|e| e.to_string())
}

#[tauri::command]
async fn api_delete(endpoint: String) -> Result<String, String> {
    let url = format!("http://localhost:8000{}", endpoint);
    let client = reqwest::Client::new();
    
    let response = client
        .delete(&url)
        .send()
        .await
        .map_err(|e| e.to_string())?;
    
    response.text().await.map_err(|e| e.to_string())
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_log::Builder::new().build())
        .invoke_handler(tauri::generate_handler![api_get, api_post, api_put, api_delete])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
