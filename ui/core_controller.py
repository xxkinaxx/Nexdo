"""Controller asli: menghubungkan UI dengan logic di core/task_manager.py.

UI hanya berbicara dengan controller ini. Error dari core (ValueError,
TaskNotFoundError, StorageError) sengaja tidak ditangkap di sini; UI yang
menampilkannya sebagai pesan error.
"""

from core import task_manager as tm


class CoreController:
    """Controller yang memakai core/task_manager.py dan data/tasks.json."""

    # ---- Membaca data ------------------------------------------------
    def get_tasks(self):
        """Semua tugas -> list[dict]."""
        return tm.get_all_tasks()

    def search_tasks(self, keyword):
        """Cari berdasarkan ID atau judul -> list[dict]."""
        return tm.search_tasks(keyword)

    def filter_tasks(self, criteria):
        """Filter tugas berdasarkan status, priority, dan category.

        Args:
            criteria (dict): {"status", "priority", "category"}; nilai None
                berarti tidak difilter. Category dicocokkan sebagian dan
                tidak peduli huruf besar/kecil.
        """
        status = criteria.get("status")
        priority = criteria.get("priority")
        category = (criteria.get("category") or "").lower()

        results = []
        for task in tm.get_all_tasks():
            if status and task.get("status") != status:
                continue
            if priority and task.get("priority") != priority:
                continue
            if category and category not in task.get("category", "").lower():
                continue
            results.append(task)
        return results

    # ---- Mengubah data -----------------------------------------------
    def add_task(self, values):
        """Tambah tugas dari data form."""
        tm.add_task(values["title"], values["deadline"],
                    task_date=values["task_date"],
                    description=values["description"],
                    priority=values["priority"],
                    category=values["category"],
                    status=values["status"])

    def update_task(self, task_id, values):
        """Ubah tugas dari data form (nama kunci values sama dengan parameter core)."""
        tm.update_task(task_id, **values)

    def change_status(self, task_id, status):
        """Ubah status tugas."""
        tm.update_task_status(task_id, status)

    def delete_task(self, task_id):
        """Hapus tugas."""
        tm.delete_task(task_id)

    # ---- Interaksi kalender ------------------------------------------
    def on_date_selected(self, date_str):
        """Tugas yang deadline-nya jatuh pada tanggal yang diklik -> list[dict]."""
        return [task for task in tm.get_all_tasks() if task.get("deadline") == date_str]
