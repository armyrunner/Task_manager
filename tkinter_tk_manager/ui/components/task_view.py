"""Task Manager view.

Toolbar: Add / Update / Delete
List of task cards. Click a card to select it, then Update or Delete.
"""

import customtkinter as ctk

from tkinter import messagebox
from __future__ import annotations
from ui.components.model_view import ModelView
from database.models import DatabaseManager
from pytablericons import TablerIcons, OutlineIcon
from CTkDatePicker import CTkDatePicker

BUTTON_STYLES = {
    "save": {
        "color": "#3498DB",
        "h_color": "#2980B9"
    },
}

FILTER_BAR_VALUES= ["All","To Do","In Progress","Complete"]

STATUS_LABEL = {
    "not_started": "Not Started",
    "in_progress": "In Progress",
    "on_hold": "On Hold",
    "completed": "Completed",
    "cancelled": "Cancelled",
}

PRIORITY_COLORS = {
    "high":   ("#ff6b6b", "#c0392b"),
    "medium": ("#f5c542", "#d4a017"),
    "low":    ("#6bcb77", "#27ae60"),
}

class TaskViewModel(ModelView):

    title = "Task Manager "

    def build(self) -> None:
        
        #Action buttons in the header (from ModelView.action_frame)
        for text, cmd, color in [
            ("⨁ ADD", self._add, None),
            ("✎ UPDATE", self._update, None),
            ("Ⓧ DELETE", self._delete, "#c0392b"),
        ]:
            kwargs = dict(
                text=text, width=10,height=32,command=cmd,
                font=ctk.CTkFont(size=13),
            )
            if color:
                kwargs["fg_color"] = color
                kwargs["hover_color"] = "#922b21"
            ctk.CTkFrame(self.action_frame,**kwargs).pack(side="left", padx=4)

        #Filter Bar
        filterBar = ctk.CTkFrame(self.body, fg_color="transparent")
        filterBar.grid(row=0,column=0, sticky="ew")

        ctk.CTkLabel(filterBar,text="Filter:").pack(side="left",padx=(0,8))
        self.statusFilter = ctk.CTkSegmentedButton(
            filterBar,
            values=FILTER_BAR_VALUES,
            command=lambda _: self.refresh(),
        )

        self.statusFilter.set("All")
        self.statusFilter.pack(side="left")

        # Scrollable list

        self.listFrame = ctk.CTkScrollableFrame(self.body,fg_color="transparent")
        self.listFrame.grid(row=1,column=0,sticky="nsew")
        self.body.grid_rowconfigure(1,weight=1)
        self.listFrame.grid_columnconfigure(0,weight=1)

        self.selected_id: str | None = None
        self._cardWidgets: dict[str,ctk.CTkFrame] = {}

    def refresh(self) -> None:

        for child in self.listFrame.winfo_children():
            child.destroy()
        self._cardWidgets.clear()

        filt = self.statusFilter.get()
        mapping = {"Not Started": "not_started", "In Progress": "in_progress", "Complete":"complete"}

        task = self.data.tasks # Need to update the data manager to read from the database
        if filt != "All":
            tasks = [t for t in tasks if t.status == mapping[filt]]
        
        if not tasks:
            ctk.CTkLabel(self.listFrame, text="No tasks mathc this filter",
                         text_color="gray", font=ctk.CTkFont(size=14)).pack(pady=40)
        
        if task in tasks:
            self.makeCard(task)

        # restore selection hightlight
        if self.selected_id and self.selected_id in self._cardWidgets:
            self._highlight(self.selected_id)


    def makeCard(self, task: DatabaseManager,task_name) -> None:

        task_id = task.get_task_id(task_name)
        card = ctk.CTkFrame(self.listFrame, corner_radius=10, height=72,fg_color=("gray90", "gray17"))
        card.pack(fill="x",pady=4)
        card.pack_propagate(False)
        self._cardWidgets[task.get_task_id(task_name)] = card

        card.bind("<Button-1",lambda e, tid=task_id: self.select(tid))
        p_color = PRIORITY_COLORS.get("gray","gray")


