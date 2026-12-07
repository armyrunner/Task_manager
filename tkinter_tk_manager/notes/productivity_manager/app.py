"""Main application window.

ProductivityApp (ctk.CTk)
  ├── CTkMenuBarPlus  (top)
  ├── NavigationBar   (left sidebar)
  └── content_frame   (swaps BaseView subclasses)
"""

from __future__ import annotations

import sys
import customtkinter as ctk

from data_manager import DataManager
from ui.navigation_bar import NavigationBar
from ui.dashboard_view import DashboardView
from ui.components.task_view import TaskView
from ui.goals_view import GoalsView

# CTkMenuBarPlus is optional-ish: if missing we still run, just without the top bar.
try:
    from CTkMenuBarPlus import CTkMenuBar, CustomDropdownMenu
    HAS_MENUBAR = True
except ImportError:
    try:
        # older / original package name
        from CTkMenuBar import CTkMenuBar, CustomDropdownMenu
        HAS_MENUBAR = True
    except ImportError:
        HAS_MENUBAR = False
        print(
            "CTkMenuBarPlus not installed — menu bar disabled.\n"
            "  pip install CTkMenuBarPlus",
            file=sys.stderr,
        )


class ProductivityApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Nexus — Productivity Manager")
        self.geometry("1280x800")
        self.minsize(960, 600)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.data = DataManager()

        # ── menu bar (top) ───────────────────────────────────────
        # CTkMenuBar packs itself at the top of `self`, so the rest of the
        # window MUST also use pack (mixing pack+grid on the same widget
        # raises TclError). We therefore wrap sidebar+content in a body frame.
        if HAS_MENUBAR:
            self._build_menu()

        body = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        self.sidebar = NavigationBar(body, command=self.switch_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.content_frame = ctk.CTkFrame(body, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 14), pady=14)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # views — instantiated once, swapped via grid  (polymorphism)
        self.views: dict[str, ctk.CTkFrame] = {
            "dashboard": DashboardView(self.content_frame, app=self),
            "tasks":     TaskView(self.content_frame, app=self),
            "goals":     GoalsView(self.content_frame, app=self),
        }
        self.current_key: str | None = None

        # default view
        self.sidebar.select("dashboard")   # highlights + calls switch_view

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # keyboard shortcuts
        self.bind_all("<Control-n>", lambda e: self._new_task())
        self.bind_all("<Control-g>", lambda e: self._new_goal())

    # ── menu ─────────────────────────────────────────────────────
    def _build_menu(self) -> None:
        self.menu = CTkMenuBar(self)

        file_btn = self.menu.add_cascade("File")
        file_dd = CustomDropdownMenu(widget=file_btn)
        file_dd.add_option(option="New Task     Ctrl+N", command=self._new_task)
        file_dd.add_option(option="New Goal     Ctrl+G", command=self._new_goal)
        file_dd.add_separator()
        file_dd.add_option(option="Save now", command=self.data.save)
        file_dd.add_separator()
        file_dd.add_option(option="Exit", command=self._on_close)

        view_btn = self.menu.add_cascade("View")
        view_dd = CustomDropdownMenu(widget=view_btn)
        view_dd.add_option(option="Dashboard", command=lambda: self.sidebar.select("dashboard"))
        view_dd.add_option(option="Task Manager", command=lambda: self.sidebar.select("tasks"))
        view_dd.add_option(option="Goals", command=lambda: self.sidebar.select("goals"))

        help_btn = self.menu.add_cascade("Help")
        help_dd = CustomDropdownMenu(widget=help_btn)
        help_dd.add_option(option="About", command=self._about)

    # ── view switching (polymorphism) ────────────────────────────
    def switch_view(self, key: str) -> None:
        if key == self.current_key:
            return
        if self.current_key is not None:
            self.views[self.current_key].grid_forget()

        view = self.views[key]
        view.grid(row=0, column=0, sticky="nsew")
        self.current_key = key

        # polymorphism: every BaseView implements on_show()
        if hasattr(view, "on_show"):
            view.on_show()

    def refresh_all(self) -> None:
        """Called after any mutation so Dashboard stats stay current."""
        for view in self.views.values():
            if hasattr(view, "refresh"):
                view.refresh()

    # ── menu / shortcut handlers ─────────────────────────────────
    def _new_task(self) -> None:
        self.sidebar.select("tasks")
        self.views["tasks"]._add()

    def _new_goal(self) -> None:
        self.sidebar.select("goals")
        self.views["goals"]._add()

    def _about(self) -> None:
        win = ctk.CTkToplevel(self)
        win.title("About")
        win.geometry("360x200")
        win.transient(self)
        win.grab_set()
        ctk.CTkLabel(win, text="Nexus", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(28, 4))
        ctk.CTkLabel(win, text="Productivity Manager\nCustomTkinter + CTkMenuBarPlus",
                     justify="center").pack()
        ctk.CTkButton(win, text="Close", width=100, command=win.destroy).pack(pady=18)

    def _on_close(self) -> None:
        self.data.save()
        self.destroy()
