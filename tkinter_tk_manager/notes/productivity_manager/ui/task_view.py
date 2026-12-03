"""Task Manager view.

Toolbar: Add / Update / Delete
List of task cards. Click a card to select it, then Update or Delete.
"""

from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from models import Task
from ui.base_view import BaseView


PRIORITY_COLORS = {
    "high":   ("#ff6b6b", "#c0392b"),
    "medium": ("#f5c542", "#d4a017"),
    "low":    ("#6bcb77", "#27ae60"),
}

STATUS_LABEL = {
    "todo": "To Do",
    "in_progress": "In Progress",
    "done": "Done ",
}


class TaskView(BaseView):
    title = "Task Manager"

    def build(self) -> None:
        # Action buttons in the header (from BaseView.action_frame)
        for text, cmd, color in [
            ("＋   Add",    self._add,    None),
            ("✎  Update",  self._update, None),
            ("✕  Delete",  self._delete, "#c0392b"),
        ]:
            kwargs = dict(
                text=text, width=110, height=32, command=cmd,
                font=ctk.CTkFont(size=13),
            )
            if color:
                kwargs["fg_color"] = color
                kwargs["hover_color"] = "#922b21"
            ctk.CTkButton(self.action_frame, **kwargs).pack(side="left", padx=4)

        # Filter bar
        filter_bar = ctk.CTkFrame(self.body, fg_color="transparent")
        filter_bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        ctk.CTkLabel(filter_bar, text="Filter:").pack(side="left", padx=(0, 8))
        self.status_filter = ctk.CTkSegmentedButton(
            filter_bar,
            values=["All", "To Do", "In Progress", "Done"],
            command=lambda _: self.refresh(),
        )
        self.status_filter.set("All")
        self.status_filter.pack(side="left")

        # Scrollable task list
        self.list_frame = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew")
        self.body.grid_rowconfigure(1, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)

        self.selected_id: str | None = None
        self._card_widgets: dict[str, ctk.CTkFrame] = {}

    def refresh(self) -> None:
        for child in self.list_frame.winfo_children():
            child.destroy()
        self._card_widgets.clear()

        filt = self.status_filter.get()
        mapping = {"To Do": "todo", "In Progress": "in_progress", "Done": "done"}
        tasks = self.data.tasks
        if filt != "All":
            tasks = [t for t in tasks if t.status == mapping[filt]]

        if not tasks:
            ctk.CTkLabel(self.list_frame, text="No tasks match this filter.",
                         text_color="gray", font=ctk.CTkFont(size=14)).pack(pady=40)
            return

        for task in tasks:
            self._make_card(task)

        # restore selection highlight
        if self.selected_id and self.selected_id in self._card_widgets:
            self._highlight(self.selected_id)

    def _make_card(self, task: Task) -> None:
        card = ctk.CTkFrame(self.list_frame, corner_radius=10, height=72,
                            fg_color=("gray90", "gray17"))
        card.pack(fill="x", pady=4)
        card.pack_propagate(False)
        self._card_widgets[task.id] = card

        # click to select
        card.bind("<Button-1>", lambda e, tid=task.id: self._select(tid))

        # priority stripe
        p_color = PRIORITY_COLORS.get(task.priority, ("gray", "gray"))
        stripe = ctk.CTkFrame(card, width=6, fg_color=p_color, corner_radius=3)
        stripe.place(x=6, y=10, relheight=0.7)

        # title + meta
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.place(x=22, y=8, relwidth=0.72, relheight=0.8)

        title_lbl = ctk.CTkLabel(info, text=task.title, anchor="w",
                                 font=ctk.CTkFont(size=14, weight="bold"))
        title_lbl.pack(fill="x")
        title_lbl.bind("<Button-1>", lambda e, tid=task.id: self._select(tid))

        meta = f"{STATUS_LABEL[task.status]}  ·  {task.priority.title()} priority"
        if task.due_date:
            meta += f"  ·  due {task.due_date}"
        meta_lbl = ctk.CTkLabel(info, text=meta, anchor="w",
                                font=ctk.CTkFont(size=11), text_color="gray")
        meta_lbl.pack(fill="x")
        meta_lbl.bind("<Button-1>", lambda e, tid=task.id: self._select(tid))

        # status pill
        pill = ctk.CTkLabel(
            card,
            text=STATUS_LABEL[task.status],
            width=90,
            font=ctk.CTkFont(size=11),
            fg_color=("#ddd", "#333"),
            corner_radius=12,
        )
        pill.place(relx=0.97, rely=0.5, anchor="e")

    def _select(self, task_id: str) -> None:
        self.selected_id = task_id
        self._highlight(task_id)

    def _highlight(self, task_id: str) -> None:
        for tid, card in self._card_widgets.items():
            if tid == task_id:
                card.configure(fg_color=("#cde4ff", "#1e3a5f"),
                               border_width=1, border_color=("#4a90d9", "#4a90d9"))
            else:
                card.configure(fg_color=("gray90", "gray17"),
                               border_width=0)

    # ── CRUD ─────────────────────────────────────────────────────
    def _add(self) -> None:
        TaskDialog(self, title="Add Task", on_save=self._save_new)

    def _update(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Update Task", "Select a task first.")
            return
        task = self.data.get_task(self.selected_id)
        if task:
            TaskDialog(self, title="Update Task", task=task, on_save=self._save_edit)

    def _delete(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Delete Task", "Select a task first.")
            return
        task = self.data.get_task(self.selected_id)
        if not task:
            return
        if messagebox.askyesno("Delete Task", f"Delete “{task.title}”?"):
            self.data.delete_task(self.selected_id)
            self.selected_id = None
            self.refresh()
            self.app.refresh_all()

    def _save_new(self, fields: dict) -> None:
        self.data.add_task(Task(**fields))
        self.refresh()
        self.app.refresh_all()

    def _save_edit(self, fields: dict) -> None:
        task = self.data.get_task(self.selected_id)
        if not task:
            return
        for k, v in fields.items():
            setattr(task, k, v)
        self.data.update_task(task)
        self.refresh()
        self.app.refresh_all()


class TaskDialog(ctk.CTkToplevel):
    """Modal-ish dialog for creating / editing a Task."""

    def __init__(self, parent: TaskView, title: str, on_save, task: Task | None = None):
        super().__init__(parent)
        self.title(title)
        self.geometry("460x480")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.on_save = on_save
        self.task = task

        pad = dict(padx=20, pady=6)

        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=18, weight="bold")).pack(
            pady=(18, 10)
        )

        ctk.CTkLabel(self, text="Title", anchor="w").pack(fill="x", **pad)
        self.title_entry = ctk.CTkEntry(self, placeholder_text="What needs to be done?")
        self.title_entry.pack(fill="x", **pad)

        ctk.CTkLabel(self, text="Description", anchor="w").pack(fill="x", **pad)
        self.desc_box = ctk.CTkTextbox(self, height=90)
        self.desc_box.pack(fill="x", **pad)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", **pad)

        left = ctk.CTkFrame(row, fg_color="transparent")
        left.pack(side="left", expand=True, fill="x", padx=(0, 8))
        ctk.CTkLabel(left, text="Priority", anchor="w").pack(fill="x")
        self.priority = ctk.CTkOptionMenu(left, values=["low", "medium", "high"])
        self.priority.pack(fill="x")

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(right, text="Status", anchor="w").pack(fill="x")
        self.status = ctk.CTkOptionMenu(right, values=["todo", "in_progress", "done"])
        self.status.pack(fill="x")

        ctk.CTkLabel(self, text="Due date (YYYY-MM-DD, optional)", anchor="w").pack(fill="x", **pad)
        self.due_entry = ctk.CTkEntry(self, placeholder_text="2026-12-31")
        self.due_entry.pack(fill="x", **pad)

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=18)
        ctk.CTkButton(btns, text="Cancel", fg_color="gray", width=120,
                      command=self.destroy).pack(side="right", padx=6)
        ctk.CTkButton(btns, text="Save", width=120, command=self._submit).pack(side="right")

        if task:
            self.title_entry.insert(0, task.title)
            self.desc_box.insert("1.0", task.description)
            self.priority.set(task.priority)
            self.status.set(task.status)
            if task.due_date:
                self.due_entry.insert(0, task.due_date)

        self.title_entry.focus()
        self.bind("<Return>", lambda e: self._submit())
        self.bind("<Escape>", lambda e: self.destroy())

    def _submit(self) -> None:
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Missing title", "A task needs a title.")
            return
        due = self.due_entry.get().strip() or None
        fields = dict(
            title=title,
            description=self.desc_box.get("1.0", "end").strip(),
            priority=self.priority.get(),
            status=self.status.get(),
            due_date=due,
        )
        self.on_save(fields)
        self.destroy()
