"""Base view class — the polymorphism hook.

Every page (Dashboard, Tasks, Goals, ...) inherits from BaseView.
The App calls `on_show()` whenever the view becomes visible and
`refresh()` when data may have changed.
"""

from __future__ import annotations

import customtkinter as ctk


class BaseView(ctk.CTkFrame):
    """Common container for all content pages."""

    title: str = "View"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app                      # back-reference to ProductivityApp
        self.data = app.data                # DataManager shortcut

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=1, column=0, sticky="nsew")
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(0, weight=1)

        self.build()                        # subclass implements this

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent", height=50)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.grid_columnconfigure(0, weight=1)

        self.header_label = ctk.CTkLabel(
            header,
            text=self.title,
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        self.header_label.grid(row=0, column=0, sticky="w")

        # Subclasses can put action buttons in header.action_frame
        self.action_frame = ctk.CTkFrame(header, fg_color="transparent")
        self.action_frame.grid(row=0, column=1, sticky="e")

    # ── hooks for subclasses (polymorphism) ──────────────────────
    def build(self) -> None:
        """Construct the unique body of this view. Called once from __init__."""
        raise NotImplementedError

    def on_show(self) -> None:
        """Called by App every time this view is selected."""
        self.refresh()

    def refresh(self) -> None:
        """Reload data from DataManager. Override in subclasses."""
        pass
