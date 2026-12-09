import os
import flet as ft
from tampilan import halaman

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    ft.run(
        halaman,
        host="0.0.0.0",
        port=port,
        view=ft.AppView.WEB_BROWSER,
        assets_dir="assets",
    )