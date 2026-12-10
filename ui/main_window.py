"""Jendela utama NEXDO (CustomTkinter).

File ini hanya mengurus tampilan. Semua data diambil dan diubah lewat
`controller` (ui/core_controller.py), yang memanggil core/task_manager.py.
"""

from tkinter import messagebox

import customtkinter as ctk

from core import task_manager as tm  # hanya untuk konstanta & tipe exception
from core.storage import StorageError

from .calendar_widget import CalendarView
from .core_controller import CoreController
from .task_form import TaskForm
from .theme import DANGER, DANGER_HOVER, DEFAULT_COLOR, PRIORITY_COLORS, STATUS_COLORS

GRAY_TEXT = ("gray40", "gray60")
TEXT_COLOR = ("gray10", "gray90")
CARD_COLOR = ("gray90", "gray17")
ACCENT = "#3E63DD"
HANDLED_ERRORS = (ValueError, tm.TaskNotFoundError, StorageError)


class NexdoApp(ctk.CTk):
    """Jendela utama aplikasi."""

    def __init__(self, controller=None):
        super().__init__()
        self.controller = controller or CoreController()

        self.title("NEXDO Task Manager")
        self.geometry("1180x780")
        self.minsize(1000, 640)

        self._form = None          # dialog form yang sedang terbuka
        self.search_visible = False
        self.filter_visible = False

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()
        self.refresh()

    # ==================================================================
    # Layout
    # ==================================================================
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(sidebar, text="NEXDO", anchor="w",
                     font=ctk.CTkFont(size=30, weight="bold")).pack(
            fill="x", padx=24, pady=(32, 0))
        ctk.CTkLabel(sidebar, text="Task Management", anchor="w",
                     text_color=GRAY_TEXT).pack(fill="x", padx=24)

        ctk.CTkLabel(sidebar, text="OVERVIEW", anchor="w", text_color=GRAY_TEXT,
                     font=ctk.CTkFont(size=11, weight="bold")).pack(
            fill="x", padx=24, pady=(36, 6))

        self.stat_labels = {}
        stats = [("total", "Total", None),
                 ("Pending", "Pending", STATUS_COLORS["Pending"]),
                 ("In Progress", "In Progress", STATUS_COLORS["In Progress"]),
                 ("Completed", "Completed", STATUS_COLORS["Completed"])]
        for key, text, color in stats:
            row = ctk.CTkFrame(sidebar, fg_color="transparent")
            row.pack(fill="x", padx=24, pady=5)
            ctk.CTkLabel(row, text=text, text_color=color or TEXT_COLOR).pack(side="left")
            count = ctk.CTkLabel(row, text="0", font=ctk.CTkFont(weight="bold"))
            count.pack(side="right")
            self.stat_labels[key] = count

        # Pengaturan tema (dipasang dari bawah ke atas)
        ctk.CTkOptionMenu(sidebar, values=["System", "Light", "Dark"],
                          command=ctk.set_appearance_mode).pack(
            side="bottom", fill="x", padx=24, pady=(4, 28))
        ctk.CTkLabel(sidebar, text="Appearance", anchor="w",
                     text_color=GRAY_TEXT).pack(side="bottom", fill="x", padx=24)

    def _build_main_area(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(3, weight=1)

        self._build_header(main)        # row 0
        self._build_search_bar(main)    # row 1 (tersembunyi)
        self._build_filter_panel(main)  # row 2 (tersembunyi)

        # Area isi yang bisa di-scroll: kalender di atas, daftar tugas di bawah
        self.content = ctk.CTkScrollableFrame(main, fg_color="transparent")
        self.content.grid(row=3, column=0, sticky="nsew", pady=(14, 0))

        self.calendar = CalendarView(self.content, on_date_click=self._on_calendar_click)
        self.calendar.pack(fill="x", pady=(0, 20))

        list_header = ctk.CTkFrame(self.content, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(list_header, text="Tasks", anchor="w",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        self.count_label = ctk.CTkLabel(list_header, text="", text_color=GRAY_TEXT)
        self.count_label.pack(side="left", padx=10)
        # Muncul hanya saat daftar sedang menampilkan sebagian tugas
        # (hasil search / filter / klik tanggal) untuk kembali ke semua tugas.
        self.show_all_button = ctk.CTkButton(
            list_header, text="Show all", width=84, height=26,
            fg_color=("gray78", "gray28"), hover_color=("gray70", "gray35"),
            text_color=TEXT_COLOR, command=self.refresh)

        self.list_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self.list_container.pack(fill="x")

    def _build_header(self, main):
        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="My Tasks", anchor="w",
                     font=ctk.CTkFont(size=26, weight="bold")).grid(
            row=0, column=0, sticky="w")

        toggle_style = dict(height=38, width=96, fg_color="transparent",
                            border_width=2, border_color=("gray65", "gray35"),
                            text_color=TEXT_COLOR, hover_color=("gray80", "gray25"))
        self.search_button = ctk.CTkButton(header, text="Search",
                                           command=self.toggle_search, **toggle_style)
        self.search_button.grid(row=0, column=1, padx=(0, 8))
        self.filter_button = ctk.CTkButton(header, text="Filter",
                                           command=self.toggle_filter, **toggle_style)
        self.filter_button.grid(row=0, column=2, padx=(0, 8))
        ctk.CTkButton(header, text="+  New Task", height=38, width=130,
                      font=ctk.CTkFont(weight="bold"),
                      command=self.open_add_form).grid(row=0, column=3)

    def _build_search_bar(self, main):
        """Search bar: baru muncul setelah tombol Search ditekan."""
        self.search_bar = ctk.CTkFrame(main, fg_color="transparent")
        self.search_bar.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        self.search_bar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(self.search_bar, height=38,
                                         placeholder_text="Search by ID or title...")
        self.search_entry.grid(row=0, column=0, sticky="ew")
        self.search_entry.bind("<Return>", lambda event: self.submit_search())

        ctk.CTkButton(self.search_bar, text="Go", width=60, height=38,
                      command=self.submit_search).grid(row=0, column=1, padx=(8, 0))
        ctk.CTkButton(self.search_bar, text="✕", width=38, height=38,
                      fg_color=("gray78", "gray28"), hover_color=("gray70", "gray35"),
                      text_color=TEXT_COLOR,
                      command=self.toggle_search).grid(row=0, column=2, padx=(8, 0))

        self.search_bar.grid_remove()  # sembunyikan sampai tombol Search ditekan

    def _build_filter_panel(self, main):
        """Panel filter: muncul/hilang saat tombol Filter ditekan."""
        self.filter_panel = ctk.CTkFrame(main, corner_radius=12, fg_color=CARD_COLOR)
        self.filter_panel.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        self.filter_panel.grid_columnconfigure((0, 1, 2), weight=1, uniform="filters")

        def field(column, label):
            frame = ctk.CTkFrame(self.filter_panel, fg_color="transparent")
            frame.grid(row=0, column=column, sticky="ew", padx=(16, 0), pady=14)
            ctk.CTkLabel(frame, text=label, anchor="w", text_color=GRAY_TEXT).pack(fill="x")
            return frame

        status_frame = field(0, "Status")
        self.filter_status = ctk.CTkOptionMenu(status_frame,
                                               values=["All", *tm.VALID_STATUSES])
        self.filter_status.pack(fill="x", pady=(2, 0))

        priority_frame = field(1, "Priority")
        self.filter_priority = ctk.CTkOptionMenu(priority_frame,
                                                 values=["All", *tm.VALID_PRIORITIES])
        self.filter_priority.pack(fill="x", pady=(2, 0))

        category_frame = field(2, "Category")
        self.filter_category = ctk.CTkEntry(category_frame, placeholder_text="Semua kategori")
        self.filter_category.pack(fill="x", pady=(2, 0))

        buttons = ctk.CTkFrame(self.filter_panel, fg_color="transparent")
        buttons.grid(row=0, column=3, padx=16, pady=(36, 14))
        ctk.CTkButton(buttons, text="Reset", width=72,
                      fg_color=("gray78", "gray28"), hover_color=("gray70", "gray35"),
                      text_color=TEXT_COLOR,
                      command=self.reset_filter).pack(side="left", padx=(0, 8))
        ctk.CTkButton(buttons, text="Apply", width=72,
                      command=self.apply_filter).pack(side="left")

        self.filter_panel.grid_remove()  # sembunyikan sampai tombol Filter ditekan

    # ==================================================================
    # Toggle Search & Filter
    # ==================================================================
    @staticmethod
    def _set_toggle_active(button, active):
        """Tombol Search/Filter terisi warna aksen saat panelnya terbuka."""
        button.configure(fg_color=ACCENT if active else "transparent",
                         text_color="white" if active else TEXT_COLOR,
                         hover_color="#5573E6" if active else ("gray80", "gray25"))

    def toggle_search(self):
        self.search_visible = not self.search_visible
        self._set_toggle_active(self.search_button, self.search_visible)
        if self.search_visible:
            self.search_bar.grid()      # tampilkan lagi (posisi diingat Tkinter)
            self.search_entry.focus()
        else:
            self.search_bar.grid_remove()
            self.search_entry.delete(0, "end")
            self.refresh()              # kembali ke daftar lengkap

    def toggle_filter(self):
        self.filter_visible = not self.filter_visible
        self._set_toggle_active(self.filter_button, self.filter_visible)
        if self.filter_visible:
            self.filter_panel.grid()
        else:
            self.filter_panel.grid_remove()

    # ==================================================================
    # Menampilkan data
    # ==================================================================
    def refresh(self):
        """Mengambil ulang semua data dari controller lalu menggambar ulang tampilan."""
        try:
            tasks = self.controller.get_tasks()
        except HANDLED_ERRORS as err:
            self._render_message(f"Gagal memuat data:\n{err}", error=True)
            return

        self._update_stats(tasks)
        self.calendar.set_tasks(tasks)
        self._show_tasks(tasks)

    def _update_stats(self, tasks):
        self.stat_labels["total"].configure(text=str(len(tasks)))
        for status in tm.VALID_STATUSES:
            count = sum(1 for task in tasks if task.get("status") == status)
            self.stat_labels[status].configure(text=str(count))

    def _clear_list(self):
        for widget in self.list_container.winfo_children():
            widget.destroy()

    def _render_message(self, text, error=False):
        self._clear_list()
        self.count_label.configure(text="")
        ctk.CTkLabel(self.list_container, text=text, justify="center",
                     text_color="#E5484D" if error else GRAY_TEXT,
                     wraplength=560).pack(pady=40)

    def _set_show_all_visible(self, visible):
        if visible:
            self.show_all_button.pack(side="left")
        else:
            self.show_all_button.pack_forget()

    def _show_tasks(self, tasks, empty_text=None, subset=False):
        """Menggambar daftar kartu tugas (kalender tidak ikut berubah).

        subset=True berarti ini hasil search/filter/klik tanggal, sehingga
        tombol "Show all" ditampilkan.
        """
        self._set_show_all_visible(subset)
        if not tasks:
            self._render_message(empty_text or
                                 "Belum ada tugas.\nKlik \"+ New Task\" untuk memulai.")
            return

        self._clear_list()
        self.count_label.configure(text=f"{len(tasks)} tugas")
        for task in tasks:
            self._build_task_card(task)

    def _build_task_card(self, task):
        card = ctk.CTkFrame(self.list_container, corner_radius=12, fg_color=CARD_COLOR)
        card.pack(fill="x", pady=5)
        card.grid_columnconfigure(0, weight=1)

        # Informasi tugas
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=0, column=0, sticky="w", padx=18, pady=14)
        ctk.CTkLabel(info, text=f"#{task['id']}   {task['title']}", anchor="w",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(fill="x")
        meta = (f"{task['category']}   •   Plan: {task['task_date']}"
                f"   •   Due: {task['deadline']}")
        ctk.CTkLabel(info, text=meta, anchor="w", text_color=GRAY_TEXT).pack(fill="x")
        if task.get("description"):
            description = task["description"].replace("\n", " ")
            if len(description) > 90:
                description = description[:87] + "..."
            ctk.CTkLabel(info, text=description, anchor="w",
                         text_color=GRAY_TEXT).pack(fill="x", pady=(2, 0))

        # Badge priority
        ctk.CTkLabel(card, text=task["priority"], width=78, height=26,
                     corner_radius=8, text_color="white",
                     fg_color=PRIORITY_COLORS.get(task["priority"], DEFAULT_COLOR),
                     font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=0, column=1, padx=8)

        # Dropdown status
        status_color = STATUS_COLORS.get(task["status"], DEFAULT_COLOR)
        status_menu = ctk.CTkOptionMenu(
            card, values=list(tm.VALID_STATUSES), width=125,
            fg_color=status_color, button_color=status_color,
            command=lambda value, tid=task["id"]: self.change_status(tid, value))
        status_menu.set(task["status"])
        status_menu.grid(row=0, column=2, padx=8)

        # Tombol aksi
        ctk.CTkButton(card, text="Edit", width=64,
                      fg_color=("gray75", "gray30"), hover_color=("gray65", "gray25"),
                      text_color=TEXT_COLOR,
                      command=lambda t=task: self.open_edit_form(t)).grid(
            row=0, column=3, padx=(8, 4))
        ctk.CTkButton(card, text="Delete", width=64,
                      fg_color=DANGER, hover_color=DANGER_HOVER,
                      command=lambda t=task: self.delete_task(t)).grid(
            row=0, column=4, padx=(4, 16))

    # ==================================================================
    # Aksi pengguna -> diteruskan ke controller
    # ==================================================================
    def _safe(self, action, error_title="Terjadi kesalahan"):
        """Menjalankan aksi controller; error ditampilkan sebagai pop-up."""
        try:
            return action()
        except HANDLED_ERRORS as err:
            messagebox.showerror(error_title, str(err))
            return None

    def submit_search(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            self.refresh()
            return
        results = self._safe(lambda: self.controller.search_tasks(keyword),
                             "Pencarian gagal")
        if results is not None:
            self._show_tasks(results, empty_text="Tidak ada tugas yang cocok.",
                             subset=True)

    def apply_filter(self):
        status = self.filter_status.get()
        priority = self.filter_priority.get()
        category = self.filter_category.get().strip()
        criteria = {
            "status": None if status == "All" else status,
            "priority": None if priority == "All" else priority,
            "category": category or None,
        }
        results = self._safe(lambda: self.controller.filter_tasks(criteria),
                             "Filter gagal")
        if results is not None:
            self._show_tasks(results, empty_text="Tidak ada tugas yang sesuai filter.",
                             subset=True)

    def reset_filter(self):
        self.filter_status.set("All")
        self.filter_priority.set("All")
        self.filter_category.delete(0, "end")
        self.refresh()

    def _on_calendar_click(self, date_str):
        """Klik tanggal di kalender -> daftar menampilkan tugas dengan deadline itu."""
        results = self._safe(lambda: self.controller.on_date_selected(date_str))
        if results is not None:
            self._show_tasks(results, empty_text=f"Tidak ada deadline pada {date_str}.",
                             subset=True)

    def change_status(self, task_id, status):
        self._safe(lambda: self.controller.change_status(task_id, status),
                   "Gagal mengubah status")
        self.refresh()

    def delete_task(self, task):
        if not messagebox.askyesno("Hapus tugas", f"Hapus tugas \"{task['title']}\"?"):
            return
        self._safe(lambda: self.controller.delete_task(task["id"]), "Gagal menghapus")
        self.refresh()

    # ---- Form tambah / edit -------------------------------------------
    def _open_form(self, on_submit, task=None):
        """Membuka dialog form (hanya satu dialog pada satu waktu)."""
        if self._form is not None and self._form.winfo_exists():
            self._form.focus()
            return
        self._form = TaskForm(self, on_submit, task=task)

    def open_add_form(self):
        self._open_form(self._handle_add)

    def open_edit_form(self, task):
        self._open_form(lambda values: self._handle_edit(task["id"], values), task=task)

    def _handle_add(self, values):
        """Dipanggil form saat Save (mode tambah). Error diteruskan ke form."""
        self.controller.add_task(values)
        self.refresh()

    def _handle_edit(self, task_id, values):
        """Dipanggil form saat Save (mode edit). Error diteruskan ke form."""
        self.controller.update_task(task_id, values)
        self.refresh()
