"""Goals view — short / mid / long term, with add / update / delete."""

from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from models import Goal
from ui.base_view import BaseView

TERM_META = {
    "short": ("Short-term", "Days to a few weeks"),
    "mid":   ("Mid-term",   "Weeks to a few months"),
    "long":  ("Long-term",  "Months to a year+"),
}


class GoalsView(BaseView):
    title = "Goals"

    def build(self) -> None:
        for text, cmd, color in [
            ("＋  Add Goal", self._add, None),
            ("✎  Update",    self._update, None),
            ("✕  Delete",    self._delete, "#c0392b"),
        ]:
            kwargs = dict(text=text, width=120, height=32, command=cmd,
                          font=ctk.CTkFont(size=13))
            if color:
                kwargs["fg_color"] = color
                kwargs["hover_color"] = "#922b21"
            ctk.CTkButton(self.action_frame, **kwargs).pack(side="left", padx=4)

        self.tabview = ctk.CTkTabview(self.body)
        self.tabview.grid(row=0, column=0, sticky="nsew")
        self.body.grid_rowconfigure(0, weight=1)

        self.lists: dict[str, ctk.CTkScrollableFrame] = {}
        self._card_widgets: dict[str, ctk.CTkFrame] = {}
        self.selected_id: str | None = None

        for term, (label, _) in TERM_META.items():
            self.tabview.add(label)
            tab = self.tabview.tab(label)
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)
            scroller = ctk.CTkScrollableFrame(tab, fg_color="transparent")
            scroller.grid(row=0, column=0, sticky="nsew")
            scroller.grid_columnconfigure(0, weight=1)
            self.lists[term] = scroller

    def refresh(self) -> None:
        self._card_widgets.clear()
        for term, scroller in self.lists.items():
            for child in scroller.winfo_children():
                child.destroy()
            goals = self.data.goals_by_term(term)
            if not goals:
                ctk.CTkLabel(
                    scroller,
                    text=f"No {TERM_META[term][0].lower()} goals yet.\nClick “Add Goal” to create one.",
                    text_color="gray",
                    font=ctk.CTkFont(size=13),
                    justify="center",
                ).pack(pady=40)
                continue
            for g in goals:
                self._make_card(scroller, g)

        if self.selected_id and self.selected_id in self._card_widgets:
            self._highlight(self.selected_id)

    def _make_card(self, parent, goal: Goal) -> None:
        card = ctk.CTkFrame(parent, corner_radius=10, height=88,
                            fg_color=("gray90", "gray17"))
        card.pack(fill="x", pady=5)
        card.pack_propagate(False)
        self._card_widgets[goal.id] = card
        card.bind("<Button-1>", lambda e, gid=goal.id: self._select(gid))

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(10, 2))

        title = ctk.CTkLabel(top, text=goal.title, anchor="w",
                             font=ctk.CTkFont(size=14, weight="bold"))
        title.pack(side="left", fill="x", expand=True)
        title.bind("<Button-1>", lambda e, gid=goal.id: self._select(gid))

        pct = ctk.CTkLabel(top, text=f"{goal.progress}%",
                           font=ctk.CTkFont(size=13, weight="bold"))
        pct.pack(side="right")

        bar = ctk.CTkProgressBar(card, height=8)
        bar.set(goal.progress / 100)
        bar.pack(fill="x", padx=14, pady=(2, 4))

        meta = goal.target_date or "no target date"
        ctk.CTkLabel(card, text=meta, font=ctk.CTkFont(size=11),
                     text_color="gray", anchor="w").pack(fill="x", padx=14)

    def _select(self, goal_id: str) -> None:
        self.selected_id = goal_id
        self._highlight(goal_id)

    def _highlight(self, goal_id: str) -> None:
        for gid, card in self._card_widgets.items():
            if gid == goal_id:
                card.configure(fg_color=("#cde4ff", "#1e3a5f"),
                               border_width=1, border_color=("#4a90d9", "#4a90d9"))
            else:
                card.configure(fg_color=("gray90", "gray17"), border_width=0)

    def _add(self) -> None:
        # default term = currently visible tab
        current_tab = self.tabview.get()
        term = next(t for t, (label, _) in TERM_META.items() if label == current_tab)
        GoalDialog(self, title="Add Goal", default_term=term, on_save=self._save_new)

    def _update(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Update Goal", "Select a goal first.")
            return
        goal = next((g for g in self.data.goals if g.id == self.selected_id), None)
        if goal:
            GoalDialog(self, title="Update Goal", goal=goal, on_save=self._save_edit)

    def _delete(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Delete Goal", "Select a goal first.")
            return
        goal = next((g for g in self.data.goals if g.id == self.selected_id), None)
        if not goal:
            return
        if messagebox.askyesno("Delete Goal", f"Delete “{goal.title}”?"):
            self.data.delete_goal(self.selected_id)
            self.selected_id = None
            self.refresh()
            self.app.refresh_all()

    def _save_new(self, fields: dict) -> None:
        self.data.add_goal(Goal(**fields))
        self.refresh()
        self.app.refresh_all()

    def _save_edit(self, fields: dict) -> None:
        goal = next((g for g in self.data.goals if g.id == self.selected_id), None)
        if not goal:
            return
        for k, v in fields.items():
            setattr(goal, k, v)
        self.data.update_goal(goal)
        self.refresh()
        self.app.refresh_all()


class GoalDialog(ctk.CTkToplevel):
    def __init__(self, parent: GoalsView, title: str, on_save,
                 goal: Goal | None = None, default_term: str = "short"):
        super().__init__(parent)
        self.title(title)
        self.geometry("460x500")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.on_save = on_save
        self.goal = goal

        pad = dict(padx=20, pady=6)

        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=18, weight="bold")).pack(
            pady=(18, 10)
        )

        ctk.CTkLabel(self, text="Title", anchor="w").pack(fill="x", **pad)
        self.title_entry = ctk.CTkEntry(self, placeholder_text="What do you want to achieve?")
        self.title_entry.pack(fill="x", **pad)

        ctk.CTkLabel(self, text="Description", anchor="w").pack(fill="x", **pad)
        self.desc_box = ctk.CTkTextbox(self, height=80)
        self.desc_box.pack(fill="x", **pad)

        ctk.CTkLabel(self, text="Term", anchor="w").pack(fill="x", **pad)
        self.term = ctk.CTkSegmentedButton(
            self, values=["short", "mid", "long"]
        )
        self.term.set(goal.term if goal else default_term)
        self.term.pack(fill="x", **pad)

        ctk.CTkLabel(self, text="Progress (0–100)", anchor="w").pack(fill="x", **pad)
        self.progress = ctk.CTkSlider(self, from_=0, to=100, number_of_steps=100,
                                      command=self._on_slider)
        self.progress.set(goal.progress if goal else 0)
        self.progress.pack(fill="x", **pad)
        self.progress_lbl = ctk.CTkLabel(self, text=f"{int(self.progress.get())}%")
        self.progress_lbl.pack()

        ctk.CTkLabel(self, text="Target date (YYYY-MM-DD, optional)", anchor="w").pack(
            fill="x", **pad
        )
        self.due_entry = ctk.CTkEntry(self, placeholder_text="2026-12-31")
        self.due_entry.pack(fill="x", **pad)

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=18)
        ctk.CTkButton(btns, text="Cancel", fg_color="gray", width=120,
                      command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=120, command=self._submit).pack(side="right")

        if goal:
            self.title_entry.insert(0, goal.title)
            self.desc_box.insert("1.0", goal.description)
            if goal.target_date:
                self.due_entry.insert(0, goal.target_date)

        self.title_entry.focus()
        self.bind("<Return>", lambda e: self._submit())
        self.bind("<Escape>", lambda e: self.destroy())

    def _on_slider(self, value) -> None:
        self.progress_lbl.configure(text=f"{int(value)}%")

    def _submit(self) -> None:
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Missing title", "A goal needs a title.")
            return
        fields = dict(
            title=title,
            description=self.desc_box.get("1.0", "end").strip(),
            term=self.term.get(),
            progress=int(self.progress.get()),
            target_date=self.due_entry.get().strip() or None,
        )
        self.on_save(fields)
        self.destroy()
