import customtkinter as ctk
from data_manager import DataManager
from views import DashboardView, MembersView, ScheduleView, NotesView

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Toastmasters Schedule Manager")
        self.geometry("1100x700")

        self.data_manager = DataManager()

        # Grid layout (1x2)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ====== SIDEBAR ======
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="TM Manager", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 20))

        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text="Dashboard", command=self.show_dashboard)
        self.btn_dashboard.grid(row=1, column=0, padx=20, pady=10)

        self.btn_members = ctk.CTkButton(self.sidebar_frame, text="Members", command=self.show_members)
        self.btn_members.grid(row=2, column=0, padx=20, pady=10)

        self.btn_schedule = ctk.CTkButton(self.sidebar_frame, text="Schedule", command=self.show_schedule)
        self.btn_schedule.grid(row=3, column=0, padx=20, pady=10)

        self.btn_notes = ctk.CTkButton(self.sidebar_frame, text="Notes / Events", command=self.show_notes)
        self.btn_notes.grid(row=4, column=0, padx=20, pady=10)

        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Light", "Dark", "System"],
                                                               command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=7, column=0, padx=20, pady=(10, 20))
        self.appearance_mode_optionemenu.set("Dark")

        # ====== MAIN CONTAINER ======
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Initialize Views
        self.views = {
            "dashboard": DashboardView(self.main_container, self.data_manager),
            "members": MembersView(self.main_container, self.data_manager),
            "schedule": ScheduleView(self.main_container, self.data_manager),
            "notes": NotesView(self.main_container, self.data_manager)
        }

        self.show_dashboard()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

    def _hide_all_views(self):
        for view in self.views.values():
            view.grid_forget()

    def show_dashboard(self):
        self._hide_all_views()
        self.views["dashboard"].refresh_view()
        self.views["dashboard"].grid(row=0, column=0, sticky="nsew")

    def show_members(self):
        self._hide_all_views()
        self.views["members"].refresh_view()
        self.views["members"].grid(row=0, column=0, sticky="nsew")

    def show_schedule(self):
        self._hide_all_views()
        self.views["schedule"].refresh_view()
        self.views["schedule"].grid(row=0, column=0, sticky="nsew")

    def show_notes(self):
        self._hide_all_views()
        self.views["notes"].refresh_view()
        self.views["notes"].grid(row=0, column=0, sticky="nsew")

if __name__ == "__main__":
    app = App()
    app.mainloop()
