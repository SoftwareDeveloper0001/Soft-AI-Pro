"""Vercel serverless entrypoint for the combined FastAPI and Gradio app."""

import os
import tempfile

# Existing project managers create SQLite files and working directories on
# import. Vercel's writable temp directory is temporary and is not persistence.
os.chdir(tempfile.gettempdir())

vercel_url = os.getenv("VERCEL_URL")
default_api_url = (
    f"https://{vercel_url}"
    if vercel_url
    else "https://senja-intan-permata.my.id"
)
os.environ.setdefault("API_BASE_URL", default_api_url)


def required_secret(name: str, minimum_length: int = 1) -> str:
    value = os.getenv(name, "").strip()
    if len(value) < minimum_length:
        raise RuntimeError(
            f"{name} wajib disetel dan minimal {minimum_length} karakter."
        )
    return value


required_secret("API_AUTH_TOKEN", minimum_length=32)
gradio_username = required_secret("GRADIO_USERNAME")
gradio_password = required_secret("GRADIO_PASSWORD", minimum_length=12)

import gradio as gr

from app import app as fastapi_app
from gradio_app import demo

app = gr.mount_gradio_app(
    fastapi_app,
    demo,
    path="/",
    auth=(gradio_username, gradio_password),
    auth_message="Masuk untuk menggunakan Soft AI Pro.",
)
