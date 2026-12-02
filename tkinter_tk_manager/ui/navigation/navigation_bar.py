
from __future__ import annotations

import customtkinter as ctk


class NavigationBar(ctk.CTkFrame):
    NAV_ITEMS = [
        ("dashboard", "Dashboard",  "⌂"),
        ("tasks",     "Tasks",      "☑"),
        ("goals",     "Goals",      "◎"),
    ]

    def __init__(self, master, command=None, **kwargs):
        super().__init__(
            master,
            width=220,
            corner_radius=0,
            fg_color=("#e8e8e8", "#1a1a1a"),
            **kwargs,
        )
        self.command = command
        self.pack_propagate(False)
        self.grid_propagate(False)

        self._build()

    def _build(self) -> None:
        # Brand
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(24, 8))

        ctk.CTkLabel(
            brand,
            text="Nelson's",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=("#1a1a2e", "#eaeaea"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="Productivity Manager",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkFrame(self, height=1, fg_color=("gray70", "gray30")).pack(
            fill="x", padx=16, pady=(8, 16)
        )

        # Nav buttons
        self.buttons: dict[str, ctk.CTkButton] = {}
        for key, label, icon in self.NAV_ITEMS:
            btn = ctk.CTkButton(
                self,
                text=f"  {icon}    {label}",
                anchor="w",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                text_color=("#222", "#ddd"),
                hover_color=("#d0d0d0", "#2a2a2a"),
                font=ctk.CTkFont(size=14),
                command=lambda k=key: self.select(k),
            )
            btn.pack(fill="x", padx=10, pady=3)
            self.buttons[key] = btn

        # Spacer
        ctk.CTkFrame(self, fg_color="transparent").pack(fill="both", expand=True)

 