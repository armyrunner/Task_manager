"""Dashboard — high-level stats and recent items."""

from __future__ import annotations

import customtkinter as ctk

from ui.base_view import BaseView


class DashboardView(BaseView):
    title = "Dashboard"

    def build(self) -> None:
        # Stat cards row
        cards = ctk.CTkFrame(self.body, fg_color="transparent")
        cards.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.stat_labels = {}
        for i, (key, caption) in enumerate([
            ("open_tasks", "Open Tasks"),
            ("done_tasks", "Completed"),
            ("short_goals", "Short-term Goals"),
            ("avg_progress", "Avg Goal Progress"),
        ]):
            card = ctk.CTkFrame(cards, corner_radius=12, height=90)
            card.grid(row=0, column=i, padx=6, sticky="nsew")
            card.grid_propagate(False)

            val = ctk.CTkLabel(card, text="–", font=ctk.CTkFont(size=28, weight="bold"))
            val.pack(pady=(16, 0))
            ctk.CTkLabel(card, text=caption, font=ctk.CTkFont(size=12),
                         text_color="gray").pack()
            self.stat_labels[key] = val

        # Two columns: recent tasks / goals
        cols = ctk.CTkFrame(self.body, fg_color="transparent")
        cols.grid(row=1, column=0, sticky="nsew")
        cols.grid_columnconfigure((0, 1), weight=1)
        cols.grid_rowconfigure(0, weight=1)
        self.body.grid_rowconfigure(1, weight=1)

        self.recent_tasks_frame = self._list_panel(cols, "Recent Tasks", 0)
        self.recent_goals_frame = self._list_panel(cols, "Active Goals", 1)

    def _list_panel(self, parent, heading: str, col: int) -> ctk.CTkScrollableFrame:
        wrapper = ctk.CTkFrame(parent, corner_radius=12)
        wrapper.grid(row=0, column=col, sticky="nsew", padx=6)
        wrapper.grid_rowconfigure(1, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(wrapper, text=heading, font=ctk.CTkFont(size=15, weight="bold"),
                     anchor="w").grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        scroller = ctk.CTkScrollableFrame(wrapper, fg_color="transparent")
        scroller.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        scroller.grid_columnconfigure(0, weight=1)
        return scroller

    def refresh(self) -> None:
        tasks = self.data.tasks
        goals = self.data.goals

        open_t = sum(1 for t in tasks if t.status != "done")
        done_t = sum(1 for t in tasks if t.status == "done")
        short_g = sum(1 for g in goals if g.term == "short")
        avg = int(sum(g.progress for g in goals) / len(goals)) if goals else 0

        self.stat_labels["open_tasks"].configure(text=str(open_t))
        self.stat_labels["done_tasks"].configure(text=str(done_t))
        self.stat_labels["short_goals"].configure(text=str(short_g))
        self.stat_labels["avg_progress"].configure(text=f"{avg}%")

        self._fill_list(self.recent_tasks_frame, [
            (t.title, t.status.replace("_", " ").title(), t.priority)
            for t in tasks[:8]
        ])
        self._fill_list(self.recent_goals_frame, [
            (g.title, g.term.title() + "-term", f"{g.progress}%")
            for g in goals[:8]
        ])

    def _fill_list(self, frame: ctk.CTkScrollableFrame, rows: list[tuple]) -> None:
        for child in frame.winfo_children():
            child.destroy()
        if not rows:
            ctk.CTkLabel(frame, text="Nothing here yet.", text_color="gray").pack(pady=20)
            return
        for title, subtitle, badge in rows:
            row = ctk.CTkFrame(frame, fg_color=("gray90", "gray17"), corner_radius=8, height=48)
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=title, font=ctk.CTkFont(size=13, weight="bold"),
                         anchor="w").pack(side="left", padx=12)
            ctk.CTkLabel(row, text=f"{subtitle}  ·  {badge}",
                         font=ctk.CTkFont(size=11), text_color="gray",
                         anchor="e").pack(side="right", padx=12)
