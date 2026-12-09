"""NEXDO - entry point tampilan GUI (CustomTkinter).

Jalankan dengan:  python gui_app.py
Versi CLI tetap tersedia lewat:  python main.py
"""

import sys

try:
    import customtkinter as ctk
except ImportError:
    print("CustomTkinter belum terpasang.\n"
          "Jalankan dulu:  pip install -r requirements.txt")
    sys.exit(1)

from ui.controller import CoreController
from ui.main_window import NexdoApp


def main():
    ctk.set_appearance_mode("System")        # ikuti tema Windows/macOS
    ctk.set_default_color_theme("blue")
    # TODO (rekan tim): ganti PlaceholderController dengan controller yang
    # memakai core/task_manager.py (lihat petunjuk di ui/controller.py).
    app = NexdoApp(controller=CoreController())
    app.mainloop()


if __name__ == "__main__":
    main()
