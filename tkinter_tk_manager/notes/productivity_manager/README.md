# Nexus Productivity Manager

A desktop productivity application built with **CustomTkinter** and **CTkMenuBarPlus**.

Features:
- Task Manager (add / update / delete)
- Goals (Short-term, Mid-term, Long-term)
- Class-based architecture with polymorphism (all views inherit from `BaseView`)
- Sidebar navigation + top menu bar
- Dark / Light / System appearance
- JSON persistence (data/ saved automatically)

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Project structure

```
productivity_manager/
├── main.py                 # Entry point
├── app.py                  # Main CTk window + layout + view switching
├── models.py               # Task, Goal dataclasses
├── data_manager.py         # Load / save JSON
├── ui/
│   ├── navigation_bar.py   # Left sidebar (NavigationBar)
│   ├── base_view.py        # Abstract-ish base for polymorphism
│   ├── dashboard_view.py
│   ├── task_view.py        # Task manager with add/edit/delete
│   └── goals_view.py
└── data/
    └── productivity.json   # Auto-created
```

## Architecture notes

- `ProductivityApp` (ctk.CTk) owns the menu bar, sidebar, and content area.
- `NavigationBar` is a `ctk.CTkFrame` that emits a callback when a nav item is clicked.
- Every page is a subclass of `BaseView`. The app calls `on_show()` / `refresh()` — this is the polymorphism hook you can extend.
- Task / Goal models live in `models.py`; persistence is isolated in `DataManager`.
