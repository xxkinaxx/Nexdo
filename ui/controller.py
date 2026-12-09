"""Penghubung antara UI dan logic.

UI TIDAK memanggil core/ secara langsung untuk data. UI hanya memanggil
method-method di sebuah "controller". Di file ini controller-nya masih
PLACEHOLDER: ia hanya mengembalikan data contoh dan mencetak pesan ke terminal.

CARA MENGERJAKAN LOGIC (untuk rekan satu tim):
1. Buat class baru (mis. `CoreController` di ui/core_controller.py) dengan
   method yang sama persis seperti PlaceholderController di bawah.
2. Isi tiap method dengan memanggil fungsi di core/task_manager.py
   (petunjuk ada pada TODO di setiap method).
3. Di gui_app.py, ganti `PlaceholderController()` dengan `CoreController()`.
   Tidak ada file UI lain yang perlu diubah.

Kontrak error: jika input tidak valid, lempar ValueError / TaskNotFoundError /
StorageError (seperti core). UI sudah menampilkannya sebagai pesan error.
"""

from .placeholder_data import get_sample_tasks
from core import task_manager


def _todo(name, *details):
    """Mencetak pemberitahuan bahwa aksi UI belum punya logic."""
    print(f"[PLACEHOLDER] {name}", *details)


class PlaceholderController:
    """Controller sementara. Ganti dengan implementasi yang memakai core."""

    # ---- Membaca data ------------------------------------------------
    def get_tasks(self):
        """Mengembalikan SEMUA tugas -> list[dict].

        Dipakai untuk daftar tugas, kalender (penanda deadline), dan statistik sidebar.
        TODO: return task_manager.get_all_tasks()
        """
        return get_sample_tasks()

    def search_tasks(self, keyword):
        """Dipanggil saat pengguna menekan Enter/Go di search bar.

        Args:
            keyword (str): kata kunci (tidak kosong).
        Returns:
            list[dict]: tugas yang cocok; UI menampilkannya di daftar.
        TODO: return task_manager.search_tasks(keyword)
        """
        _todo("search_tasks", repr(keyword))
        return get_sample_tasks()

    def filter_tasks(self, criteria):
        """Dipanggil saat tombol Apply pada panel filter ditekan.

        Args:
            criteria (dict): {"status": str|None, "priority": str|None,
                              "category": str|None}. None = tidak difilter.
                              Dict dengan semua nilai None = reset filter.
        Returns:
            list[dict]: tugas yang lolos filter; UI menampilkannya di daftar.
        TODO: filter hasil get_all_tasks() sesuai criteria.
        """
        _todo("filter_tasks", criteria)
        return get_sample_tasks()

    # ---- Mengubah data -----------------------------------------------
    def add_task(self, values):
        """Dipanggil dari form New Task.

        Args:
            values (dict): kunci title, description, task_date, deadline,
                priority, category, status (semuanya string dari form).
        TODO: task_manager.add_task(values["title"], values["deadline"], ...)
        """
        _todo("add_task", values)

    def update_task(self, task_id, values):
        """Dipanggil dari form Edit Task (values sama seperti add_task).

        TODO: task_manager.update_task(task_id, **values)
        """
        _todo("update_task", task_id, values)

    def change_status(self, task_id, status):
        """Dipanggil saat dropdown status pada kartu tugas diganti.

        TODO: task_manager.update_task_status(task_id, status)
        """
        _todo("change_status", task_id, status)

    def delete_task(self, task_id):
        """Dipanggil setelah pengguna mengonfirmasi hapus.

        TODO: task_manager.delete_task(task_id)
        """
        _todo("delete_task", task_id)

    # ---- Interaksi kalender ------------------------------------------
    def on_date_selected(self, date_str):
        """Dipanggil saat sebuah tanggal di kalender diklik (format YYYY-MM-DD).

        Belum dipakai UI untuk apa pun; bisa dipakai untuk memfilter daftar
        berdasarkan deadline/tanggal tertentu.
        """
        _todo("on_date_selected", date_str)

class CoreController:
    """Penghubung antara UI CustomTkinter dan logic di core/task_manager.py."""

    def get_tasks(self):
        return task_manager.get_all_tasks()

    def search_tasks(self, keyword):
        return task_manager.search_tasks(keyword)

    def filter_tasks(self, criteria):
        tasks = task_manager.get_all_tasks()
        status = criteria.get("status")
        priority = criteria.get("priority")
        category = criteria.get("category")

        filtered = []
        for task in tasks:
            if status and task.get("status") != status:
                continue
            if priority and task.get("priority") != priority:
                continue
            if category and task.get("category", "").lower() != category.lower():
                continue
            filtered.append(task)
        return filtered

    def add_task(self, values):
        task_manager.add_task(
            title=values["title"],
            deadline=values["deadline"],
            task_date=values.get("task_date") or None,
            description=values.get("description", ""),
            priority=values.get("priority", "Medium"),
            category=values.get("category", "General"),
            status=values.get("status", "Pending"),
        )

    def update_task(self, task_id, values):
        task_manager.update_task(
            task_id,
            title=values.get("title"),
            description=values.get("description"),
            task_date=values.get("task_date") or None,
            deadline=values.get("deadline"),
            priority=values.get("priority"),
            category=values.get("category"),
            status=values.get("status"),
        )

    def change_status(self, task_id, status):
        task_manager.update_task_status(task_id, status)

    def delete_task(self, task_id):
        task_manager.delete_task(task_id)

    def on_date_selected(self, date_str):
        # Disiapkan jika nanti ingin memfilter tugas berdasarkan tanggal kalender
        pass
