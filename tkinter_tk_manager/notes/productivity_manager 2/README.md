# Nexus Productivity Manager

A desktop productivity application built with **CustomTkinter** and **CTkMenuBarPlus**.

Features:
- Task Manager (add / update / delete)
- Goals (Short-term, Mid-term, Long-term)
- Class-based architecture with polymorphism (all views inherit from `BaseView`)
- Sidebar navigation + top menu bar
- Dark / Light / System appearance
- sqlite3 persistence (`data/productivity.db`, written on every mutation)

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

`sqlite3` is part of the Python standard library — nothing extra to install for the database.

## Project structure

```
productivity_manager/
├── main.py                 # Entry point
├── app.py                  # Main CTk window + layout + view switching
├── models.py               # Task, Goal dataclasses
├── data_manager.py         # sqlite3 CRUD (DataManager)
├── ui/
│   ├── navigation_bar.py   # Left sidebar (NavigationBar)
│   ├── base_view.py        # Abstract-ish base for polymorphism
│   ├── dashboard_view.py
│   ├── task_view.py        # Task manager with add/edit/delete
│   └── goals_view.py
└── data/
    └── productivity.db     # Auto-created on first run
```

## Architecture notes

- `ProductivityApp` (ctk.CTk) owns the menu bar, sidebar, and content area.
- `NavigationBar` is a `ctk.CTkFrame` that emits a callback when a nav item is clicked.
- Every page is a subclass of `BaseView`. The app calls `on_show()` / `refresh()` — this is the polymorphism hook you can extend.
- Task / Goal models live in `models.py`; persistence is isolated in `DataManager`.
- Views still call `data.add_task` / `update_task` / `delete_task` (and the goal equivalents). Those methods now `INSERT` / `UPDATE` / `DELETE` in sqlite3 and commit immediately.
- `File → Save now` and window close run a WAL checkpoint so the `.db` file on disk is fully flushed.
- If you still have an old `data/productivity.json` from the previous version, the first launch imports it into sqlite3 and renames the JSON to `productivity.json.bak`.
