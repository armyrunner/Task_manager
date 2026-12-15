

from __future__ import annotations

import customtkinter as ctk


class ModelView(ctk.CTkFrame):

    title: str = "View"

    def __init__(self,master,app,**kwargs):
        super().__init__(master,fg_color="transparent",**kwargs)

        self.app = app        #back-reference
        self.data = app.data  #DataManger shortcut

        self.grid_rowconfigure(0,weight=1)
        self.grid_columnconfigure(0,weight=1)

        self.model_header()
        self.body = ctk.CTkFrame(self,fg_color="transparent")
        self.body.grid(row=1,column=0,sticky="nsew")
        self.body.grid_rowconfigure(1,weight=1)
        self.body.grid_columnconfigure(0,weight=1)
        

    def model_header(self) -> None:
        
        header = ctk.CTkFrame(self,fg_color="transparent")
        header.grid(row=0,column=0,sticky="ew",pady=(0, 12))
        header.grid_rowconfigure(0,weight=1)
        header.grid_columnconfigure(0,weight=1)

        self.header_label = ctk.CTkLabel(
            header,
            text=self.title,
            corner_radius=8,
            border_with=2,
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            anchor="w"
        )

        self.header_label.grid(row=0,column=0,sticky="w")

         # Subclasses can put action buttons in header.action_frame
        self.action_frame = ctk.CTkFrame(header, fg_color="transparent")
        self.action_frame.grid(row=0, column=1, sticky="e")

        self.build()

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
