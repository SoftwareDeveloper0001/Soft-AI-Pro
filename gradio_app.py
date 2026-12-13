"""Gradio frontend for the Soft AI Pro FastAPI backend."""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import gradio as gr

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api_client import api_client

api_client.set_base_url(
    os.getenv("API_BASE_URL", "http://127.0.0.1:5000")
)


def check_api() -> tuple[str, Dict[str, Any]]:
    response = api_client.get_status()
    if response.get("success"):
        return "API terhubung.", response
    return f"API tidak terhubung: {response.get('error', 'Terjadi kesalahan.')}", response


def load_projects() -> Dict[str, Any]:
    return api_client.get_all_projects()


def parse_project_id(project_id: Optional[float]) -> Optional[int]:
    try:
        if project_id is None or project_id <= 0:
            return None
        parsed_id = int(project_id)
        return parsed_id if float(project_id) == parsed_id else None
    except (TypeError, ValueError, OverflowError):
        return None


def create_project(
    name: str,
    description: str,
    project_type: str,
    programming_language: str,
) -> tuple[str, Dict[str, Any], Dict[str, Any]]:
    if not name or not name.strip():
        response = {"success": False, "error": "Nama project tidak boleh kosong."}
        return response["error"], response, load_projects()

    response = api_client.create_project(
        name=name.strip(),
        description=description or "",
        project_type=project_type,
        programming_language=programming_language,
    )
    message = (
        f"Project berhasil dibuat dengan ID {response.get('project_id')}."
        if response.get("success")
        else f"Gagal membuat project: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response, load_projects()


def delete_project(project_id: Optional[float]) -> tuple[str, Dict[str, Any], Dict[str, Any]]:
    project_id = parse_project_id(project_id)
    if project_id is None:
        response = {"success": False, "error": "Masukkan ID project yang valid."}
        return response["error"], response, load_projects()

    response = api_client.delete_project(project_id)
    message = (
        "Project berhasil dihapus."
        if response.get("success")
        else f"Gagal menghapus project: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response, load_projects()


def fetch_figma(
    project_id: Optional[float],
    figma_url: str,
    figma_token: str,
) -> tuple[str, Dict[str, Any]]:
    project_id = parse_project_id(project_id)
    if project_id is None:
        response = {"success": False, "error": "Masukkan ID project yang valid."}
    elif not figma_url or not figma_token:
        response = {"success": False, "error": "URL Figma dan token wajib diisi."}
    else:
        response = api_client.fetch_figma_design(
            project_id, figma_url.strip(), figma_token
        )

    message = (
        "Design Figma berhasil diambil."
        if response.get("success")
        else f"Gagal mengambil design: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response


def get_figma_components(project_id: Optional[float]) -> tuple[str, Dict[str, Any]]:
    project_id = parse_project_id(project_id)
    if project_id is None:
        response = {"success": False, "error": "Masukkan ID project yang valid."}
    else:
        response = api_client.get_figma_components(project_id)

    message = (
        "Komponen berhasil dimuat."
        if response.get("success")
        else f"Gagal memuat komponen: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response


def analyze_project(
    project_id: Optional[float],
    features_json: str,
) -> tuple[str, Dict[str, Any]]:
    project_id = parse_project_id(project_id)
    if project_id is None:
        response = {"success": False, "error": "Masukkan ID project yang valid."}
    else:
        try:
            features = json.loads(features_json or "[]")
        except json.JSONDecodeError as error:
            response = {"success": False, "error": f"JSON fitur tidak valid: {error}"}
        else:
            if not isinstance(features, list) or not all(
                isinstance(feature, dict) for feature in features
            ):
                response = {
                    "success": False,
                    "error": "Fitur harus berupa array JSON yang berisi object.",
                }
            else:
                response = api_client.analyze_project(project_id, features)

    message = (
        "Analisis Gemini selesai."
        if response.get("success")
        else f"Analisis gagal: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response


def save_api_url(api_base_url: str) -> str:
    try:
        api_client.set_base_url(api_base_url)
    except ValueError as error:
        return str(error)
    return f"API Base URL disimpan untuk sesi ini: {api_client.base_url}"


def backup_database() -> tuple[str, Dict[str, Any]]:
    response = api_client.backup_database()
    message = (
        f"Backup berhasil: {response.get('backup_path', 'selesai')}."
        if response.get("success")
        else f"Backup gagal: {response.get('error', 'Terjadi kesalahan.')}"
    )
    return message, response


with gr.Blocks(title="Soft AI Pro") as demo:
    gr.Markdown("# Soft AI Pro\nFrontend Gradio untuk backend FastAPI.")

    with gr.Tab("Dashboard"):
        api_status = gr.Markdown("Tekan tombol untuk memeriksa koneksi backend.")
        api_status_json = gr.JSON(label="Status API")
        check_api_button = gr.Button("Cek koneksi API")
        projects_dashboard = gr.JSON(label="Daftar project")
        refresh_dashboard_button = gr.Button("Muat project")
        check_api_button.click(check_api, outputs=[api_status, api_status_json])
        refresh_dashboard_button.click(load_projects, outputs=projects_dashboard)

    with gr.Tab("Projects"):
        gr.Markdown("## Buat project")
        with gr.Row():
            project_name = gr.Textbox(label="Nama project")
            project_type = gr.Dropdown(
                choices=[
                    "Web Application",
                    "Mobile App",
                    "Desktop Software",
                    "AI/ML Project",
                    "Database System",
                ],
                value="Web Application",
                label="Tipe project",
            )
            programming_language = gr.Dropdown(
                choices=["Python", "JavaScript", "TypeScript", "Java", "C++", "C#"],
                value="Python",
                label="Bahasa pemrograman",
            )
        project_description = gr.Textbox(label="Deskripsi", lines=3)
        create_button = gr.Button("Buat project", variant="primary")
        create_status = gr.Markdown()
        create_response = gr.JSON(label="Hasil")

        gr.Markdown("## Daftar dan hapus project")
        project_list = gr.JSON(label="Project")
        refresh_projects_button = gr.Button("Refresh daftar")
        delete_project_id = gr.Number(label="ID project yang akan dihapus", precision=0)
        delete_button = gr.Button("Hapus project")
        delete_status = gr.Markdown()
        delete_response = gr.JSON(label="Hasil penghapusan")

        create_button.click(
            create_project,
            inputs=[
                project_name,
                project_description,
                project_type,
                programming_language,
            ],
            outputs=[create_status, create_response, project_list],
        )
        refresh_projects_button.click(load_projects, outputs=project_list)
        delete_button.click(
            delete_project,
            inputs=delete_project_id,
            outputs=[delete_status, delete_response, project_list],
        )

    with gr.Tab("Figma"):
        figma_project_id = gr.Number(label="ID project", precision=0)
        figma_url = gr.Textbox(label="URL Figma")
        figma_token = gr.Textbox(label="Figma access token", type="password")
        fetch_figma_button = gr.Button("Ambil design")
        figma_status = gr.Markdown()
        figma_response = gr.JSON(label="Hasil Figma")
        fetch_figma_button.click(
            fetch_figma,
            inputs=[figma_project_id, figma_url, figma_token],
            outputs=[figma_status, figma_response],
        )
        components_button = gr.Button("Muat komponen Figma")
        components_status = gr.Markdown()
        components_response = gr.JSON(label="Komponen")
        components_button.click(
            get_figma_components,
            inputs=figma_project_id,
            outputs=[components_status, components_response],
        )

    with gr.Tab("Analisis Gemini"):
        analysis_project_id = gr.Number(label="ID project", precision=0)
        features_input = gr.Textbox(
            label="Fitur dalam format JSON array",
            value="[]",
            lines=8,
            placeholder='[{"name": "Login", "description": "Autentikasi pengguna"}]',
        )
        analyze_button = gr.Button("Analisis project", variant="primary")
        analysis_status = gr.Markdown()
        analysis_response = gr.JSON(label="Hasil analisis")
        analyze_button.click(
            analyze_project,
            inputs=[analysis_project_id, features_input],
            outputs=[analysis_status, analysis_response],
        )

    with gr.Tab("Pengaturan"):
        api_base_url = gr.Textbox(
            label="API Base URL",
            value=api_client.base_url,
            placeholder="https://api.domain-anda.com",
        )
        save_api_url_button = gr.Button("Simpan URL API")
        settings_status = gr.Markdown()
        save_api_url_button.click(
            save_api_url, inputs=api_base_url, outputs=settings_status
        )

        gr.Markdown("## Database")
        backup_button = gr.Button("Backup database")
        backup_status = gr.Markdown()
        backup_response = gr.JSON(label="Hasil backup")
        backup_button.click(
            backup_database, outputs=[backup_status, backup_response]
        )

    demo.load(load_projects, outputs=projects_dashboard)


if __name__ == "__main__":
    api_auth_token = os.getenv("API_AUTH_TOKEN", "").strip()
    gradio_username = os.getenv("GRADIO_USERNAME", "").strip()
    gradio_password = os.getenv("GRADIO_PASSWORD", "").strip()
    if len(api_auth_token) < 32:
        raise RuntimeError("API_AUTH_TOKEN wajib disetel dan minimal 32 karakter.")
    if not gradio_username or len(gradio_password) < 12:
        raise RuntimeError(
            "GRADIO_USERNAME wajib disetel dan GRADIO_PASSWORD minimal 12 karakter."
        )

    demo.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "127.0.0.1"),
        server_port=int(os.getenv("PORT", os.getenv("GRADIO_SERVER_PORT", "7860"))),
        share=False,
        auth=(gradio_username, gradio_password),
    )
