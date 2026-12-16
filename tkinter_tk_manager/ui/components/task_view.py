"""Task Manager view.

Toolbar: Add / Update / Delete
List of task cards. Click a card to select it, then Update or Delete.
"""

import customtkinter as ctk

from tkinter import messagebox
from __future__ import annotations
from ui.components.model_view import ModelView
from database.connection import DatabaseManager as data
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
        mapping = {"To Do": "not_started", "In Progress": "in_progress", "Complete":"completed"}

        task = self.data.get_all_tasks() # Need to update the data manager to read from the database
        if filt != "All":
            tasks = [t for t in tasks if t["status"] == mapping[filt]]
        
        if not tasks:
            ctk.CTkLabel(self.listFrame, text="No tasks mathc this filter",
                         text_color="gray", font=ctk.CTkFont(size=14)).pack(pady=40)
        
        if task in tasks:
            self.makeCard(task)

        # restore selection hightlight
        if self.selected_id and self.selected_id in self._cardWidgets:
            self._highlight(self.selected_id)


    def makeCard(self, task: dict) -> None:

        task_id = str(task["id"])

        card = ctk.CTkFrame(self.listFrame, corner_radius=10, height=72,fg_color=("gray90", "gray17"))
        card.pack(fill="x",pady=4)
        card.pack_propagate(False)
        self._cardWidgets[task_id] = card

        #Click to Select
        card.bind("<Button-1",lambda e, tid=task_id: self.select(tid))

        #Priority stripe
        p_color = PRIORITY_COLORS.get(task.get("priority","low"),"gray","gray")

        stripe = ctk.CTkFrame(card, width=6, fg_color=p_color,corner_radius=3)
        stripe.place(x=6,y=10, relheight=0.7)

        #Title and metadata
        info = ctk.CTkFrame(card,fg_color="transparent")
        info.place(x=22, y=8, relwidth=0.72, relheight=0.8)

        title_lbl = ctk.CTkLabel(info, text=task["task_name"], anchor="w", font=ctk.CTkFont(size=14,weight="bold"))

        title_lbl.pack(fill="x")
        title_lbl.bind("<Button-1>", lambda e, tid=task_id: self.select(tid))

        #Status Label
        status = task.get("status","not_started")
        status_text = STATUS_LABEL.get(status,status)

        meta = f"{status_text} | {task.get("priority","low").title()} priority"

        if task.get("due_date"):
            meta += f" | due{task["due_date"]}" 

        meta_lbl = ctk.CTkLabel(
            info, 
            text=meta,
            anchor="w",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        meta_lbl.pack(fill="x")
        meta_lbl.bind(
            "<Button-1>", lambda e, tid=task_id: self.select(tid)
            )

        #Status pill
        pill = ctk.CTkLabel(
            card,
            text=status_text,
            width=90,
            font=ctk.CTkFont(size=11),
            fg_color=("#ddd","#333"),
            corner_radius=3
            )
        
        pill.place(relx=0.97,rely=0.5,anchor="e")
        pill.bind(
            "<Button-1>", lambda e, tid=task_id: self.select(tid)
        )

    def select(self, task_id: str) -> None:
        self.selected_id(task_id)
        self.highlight(task_id)

    def highlight(self, task_id: str) -> None:
        for tid, card in self._cardWidgets.items():
            if tid == task_id:
                card.configure(fg_color=("#cde4ff,#1e3a5f"), 
                               border_width=1, border_color=("#4a90d9","#4a90d9"))
            else:
                card.configure(fg_color=("gray90", "gray17"),
                               border_width=0)
    
    def _add(self) -> None:
        TaskDialog(self,title="Add Task", on_save=self._saveNow)

    def _update(self) -> None:
        if not self.selected_id:
            messagebox.showinfo("Update Task", "Select a task first, silly!!")
            return
        task = task.data.get_one_task(self.selected_id)

        if task:
            TaskDialog(self, title="Update Task", task=task, on_save=self._save_edit)

    def _delete(self, task: dict) -> None:
        if not self.selected_id:
            messagebox.showinfo("Delete Task", "Select a task to delete!!")
            return
        task = self.data.delete_task(self.selected_id)
        
        if not task:
            return
        
        if messagebox.askyesno("Delete Task", f"Delete {task["task_name"]}?"):
            self.data.delete_task(self.selected_id)
            self.selected_id = None
            self.refresh()
            self.app.refresh_all()
    
    def _saveNow(self, fields: dict) -> None:
        self.data.
    
class TaskDialog(ctk.CTkToplevel):
    pass