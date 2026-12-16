"""
Program File: app.py

Gathers all the other files (sidebar, task_table) with
components dropdown,button for the side bar

In a nut shell this file owns the window, main loop, and 
any event loop.
        
class App ( main window)
    Initializxe
        create main widow
        configure window size - possiblly global to make it more dynamic for resizing

        create left sidebar frame
        create right sidebar frame

        create sidebar inside left frame - brought in by sidebar.py
        create task_view inside right frame - brought in by task_view.py
    end Initialize

end class

"""

import customtkinter as ctk
from CTkMenuBarPlus import CTkMenuBar, CustomDropdownMenu
from pytablericons import TablerIcons, OutlineIcon

from ui.navigation.navigation_bar import NavigationBar
from ui.components.button import Button
from database.connection import DatabaseManager
# from ui.components.add_model import AddModel 
# from ui.components.update_model import UpdateModel
# from ui.components.delete_model import DeleteModel

#from ui.pages.dashboard import DashBoard
# from ui.pages.goalspage import GoalsPage
# from ui.pages.reportspage import ReportsPage


BUTTON_STYLES = {
    "home":{
        "home": "#3498DB",
        "h_color": "#2980B9",
    },
}

class ProductivityApp(ctk.CTk):
    
    def __init__(self) -> None:
        super().__init__()
        self.screen_height = 1280
        self.screen_width = 800

        self.title("Nelson's - Productivity Manager")
 
        self.minsize(960,600)
        
    # Disabling the resizing of the app 
        self.resizable(False,False) 

    # Configure the main functional area 
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.data = DatabaseManager()
        self._buildMenu()

        # Main Content Frame
        body = ctk.CTkFrame(self,fg_color="transparent",corner_radius=0)
        body.pack(fill="both",expand=True)
        body.grid_rowconfigure(0,weight=1)
        body.grid_columnconfigure(1,weight=1)

        # Navigation Bar - Moving from sidebar to Menu System 
        self.navigation = NavigationBar(body, command=self.switchView)
        self.navigation.grid(row=0,column=0,sticky="nsew")

        self.contentFrame = ctk.CTkFrame(body,fg_color="#F4F6F8")
        self.contentFrame.grid(row=0,column=1,sticky="nsew",padx=(8,14),pady=14)
        self.contentFrame.grid_rowconfigure(0,weight=1)
        self.contentFrame.grid_columnconfigure(0,weight=1)

        # Currently displayed page or Model
        self.activeView: str | None = None

        self.viewPage: dict[str, ctk.CTkFrame] ={
            #"dashboard": DashBoard(self.contentFrame,app=self),
            # "tasks":     TaskView(self.contentFrame,app=self),
            # "goals": GoalsView(self.contentFrame,app=self),
        }

        #default view
        # self.navigation.select("dashboard") #highlights + Calls SwitchView
        # self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Shortcuts for the menu options - this is optional functionality
        # self.bind_all("<Control-n>", lambda e: self._newTask())
        # self.bind_all("<Control-g>", lambda e: self._newGoal())

        #Icon Images
    def createIcon(self, icon, size=24, ctk_image=False):
        color = "#FFFFFF" if ctk.get_appearance_mode() == "Dark" else "#242424"

        image = TablerIcons.load(icon, size=size, color=color)

        if ctk_image:
            return ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=(size, size)
            )

        return image

    def _buildMenu(self) -> None:
        self.menu = CTkMenuBar(self)
        
        # Icon setup
        exitIcon = self.createIcon(OutlineIcon.LOGOUT)
        saveIcon = self.createIcon(OutlineIcon.DEVICE_FLOPPY)
        settingIcon = self.createIcon(OutlineIcon.SETTINGS)
        taskIcon = self.createIcon(OutlineIcon.LIST_CHECK)
        goalIcon = self.createIcon(OutlineIcon.STAR)
        dashboardIcon = self.createIcon(OutlineIcon.DASHBOARD)
        goalDashboardIcon = self.createIcon(OutlineIcon.NOTES)
        helpIcon = self.createIcon(OutlineIcon.HELP_CIRCLE)
        aboutIcon = self.createIcon(OutlineIcon.INFO_CIRCLE)

        # File DropDown Menu
        fileBtn = self.menu.add_cascade("File")
        fileDRDW = CustomDropdownMenu(widget=fileBtn)
        fileDRDW.add_option(option="New Task ",icon=taskIcon,command=self._newTask)
        fileDRDW.add_option(option="New Goal ",icon=goalIcon,command=self._newGoal)
        fileDRDW.add_separator()
        fileDRDW.add_option(option="Save",icon=saveIcon) # Needs Command - update to use sqlite3
        fileDRDW.add_separator()
        fileDRDW.add_option(option="Settings",icon=settingIcon, command=self._settings)
        fileDRDW.add_option(option="Exit ",icon=exitIcon,command=self._logout)

        #View DropDown Menu 
        viewBtn = self.menu.add_cascade("View")
        viewDRDW = CustomDropdownMenu(widget=viewBtn)
        viewDRDW.add_option(option="Dashboard ",icon=dashboardIcon,command=lambda: self.navigation.select("dashboard"))
        viewDRDW.add_option(option="Task Manager ",icon=taskIcon,command=lambda: self.navigation.select("tasks"))
        viewDRDW.add_option(option="Goals",icon=goalDashboardIcon,command=lambda: self.navigation.select("goals")) 

        # Reports DropDown Menu
        # TODO: update all commands(tasks,goals,full report) and icons(task,goals,fullreport)
        rptBtn = self.menu.add_cascade("Reports")
        rptDRDW = CustomDropdownMenu(widget=rptBtn)
        tksDRDW = rptDRDW.add_submenu("Tasks")
        tksDRDW.add_option(option="Current Tasks ")
        tksDRDW.add_option(option="Completed Tasks ")
        tksDRDW.add_option(option="By Category")
        rptDRDW.add_separator()
        glDRDW = rptDRDW.add_submenu("Goals")
        glDRDW.add_option(option="Short Term")
        glDRDW.add_option(option="Mid Term")
        glDRDW.add_option(option="Long Term ")
        rptDRDW.add_option(option="Full Report") 

        #Help DropDown Menu 
        helpBtn = self.menu.add_cascade("Help")
        helpDRDW = CustomDropdownMenu(widget=helpBtn)
        helpDRDW.add_option(option="Help ",icon=helpIcon,command=self._newTask)
        helpDRDW.add_option(option="About ",icon=aboutIcon,command=self._about)

    def switchView(self, key:str) -> None:
        if key == self.activeView:
            return
        if self.activeView is not None:
            self.viewPage[self.activeView].grid_forget()

        view = self.viewPage[key]
        view.grid(row=0,column=0, sticky="nsew")
        self.activeView = key

        if hasattr(view, "onShow"):
            view.onShow()

    def clearView(self) -> None:
        for view in self.viewPage.values():
            if hasattr(view, "refresh"):
                view.refresh()
    
    def _newTask(self) -> None:
        self.navigation.select("tasks")
        self.viewPage["tasks"]._add()

    def _newGoal(self) -> None:
        self.navigation.select("goals")
        self.viewPage["goals"]._add()
    
    def _about(self) -> None:
        win = ctk.CTkToplevel(self)
        win.title("About")
        win.geometry("360x200")
        win.transient(self)
        win.grab_set()
        ctk.CTkLabel(win,text="Nelson's", font=ctk.CTkFont(size=22,weight="bold")).pack(pady=(28,4))
        ctk.CTkLabel(win,text="Productivity Manager - Version 1.0.0",justify="center").pack()
        ctk.CTkButton(win, text="Close",image=self.exitIcon,command=win.destroy).pack(pady=18)
    
    def _settings(self) -> None:
        win = ctk.CTkToplevel(self)
        win.title("Settings")
        win.geometry("360x200")
        win.transient(self)
        win.grab_set()
        
        closeIcon = self.createIcon(OutlineIcon.LOGOUT,ctk_image=True)
        # Appearance switcher at the bottom
        bottom = ctk.CTkFrame(win, fg_color="transparent")
        bottom.pack(fill="x", padx=14, pady=(0, 20))
        ctk.CTkButton(win, text="Close",image=closeIcon,command=win.destroy).pack(pady=18)

        ctk.CTkLabel(bottom, text="Appearance", font=ctk.CTkFont(size=11),
                     text_color="gray").pack(anchor="w", pady=(0, 4))

        self.appearance_menu = ctk.CTkOptionMenu(
            bottom,
            values=["Dark", "Light", "System"],
            command=self._change_appearance,
            width=180,
        )
        self.appearance_menu.set("System")
        self.appearance_menu.pack(fill="x")

    def _change_appearance(self, mode: str) -> None:
        ctk.set_appearance_mode(mode.lower())
    
    def _logout(self):
        self.destroy()

    def run(self):
        self.mainloop()

  
