import customtkinter as ctk
from data_manager import DataManager

class BaseView(ctk.CTkFrame):
    def __init__(self, master, data_manager: DataManager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.data_manager = data_manager
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.setup_ui()

    def setup_ui(self):
        pass

    def refresh_view(self):
        pass

class DashboardView(BaseView):
    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        ctk.CTkLabel(header_frame, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w")

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Tabs
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        self.tabview.add("Member Overview")
        self.tabview.add("Schedule Timetable")
        
        # --- Tab 1: Member Overview ---
        self.tabview.tab("Member Overview").grid_rowconfigure(0, weight=1)
        self.tabview.tab("Member Overview").grid_columnconfigure(0, weight=1)
        
        self.stats_frame = ctk.CTkScrollableFrame(self.tabview.tab("Member Overview"), label_text="Member Stats (Project & Roles)")
        self.stats_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # --- Tab 2: Schedule Timetable ---
        self.tabview.tab("Schedule Timetable").grid_rowconfigure(2, weight=1)
        self.tabview.tab("Schedule Timetable").grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.tabview.tab("Schedule Timetable"), text="Upcoming Schedules", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, pady=5)
        
        # Pagination controls
        self.sched_page = 0
        self.sched_per_page = 5
        
        page_frame = ctk.CTkFrame(self.tabview.tab("Schedule Timetable"), fg_color="transparent")
        page_frame.grid(row=1, column=0, pady=5)
        
        self.btn_prev = ctk.CTkButton(page_frame, text="< Prev", width=60, command=self.prev_page)
        self.btn_prev.pack(side="left", padx=5)
        
        self.lbl_page = ctk.CTkLabel(page_frame, text="Page 1")
        self.lbl_page.pack(side="left", padx=10)
        
        self.btn_next = ctk.CTkButton(page_frame, text="Next >", width=60, command=self.next_page)
        self.btn_next.pack(side="left", padx=5)

        self.timetable_frame = ctk.CTkScrollableFrame(self.tabview.tab("Schedule Timetable"), orientation="horizontal")
        self.timetable_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

    def prev_page(self):
        if self.sched_page > 0:
            self.sched_page -= 1
            self.refresh_schedules()

    def next_page(self):
        max_page = max(0, (len(self.data_manager.schedules) - 1) // self.sched_per_page)
        if self.sched_page < max_page:
            self.sched_page += 1
            self.refresh_schedules()

    def refresh_view(self):
        self.refresh_stats()
        self.refresh_schedules()

    def refresh_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        roles_list = self.data_manager.config.get("roles", [])
        headers = ["Name", "Proj. Level"] + roles_list
        for col, text in enumerate(headers):
            ctk.CTkLabel(self.stats_frame, text=text, font=ctk.CTkFont(weight="bold")).grid(row=0, column=col, padx=10, pady=5, sticky="w")
            
        members = self.data_manager.get_all_members()
        # Sort by project level then name
        members = sorted(members, key=lambda m: (-m.project_level, m.name))
        
        for row, m in enumerate(members, start=1):
            ctk.CTkLabel(self.stats_frame, text=m.name).grid(row=row, column=0, padx=10, pady=2, sticky="w")
            
            # Highlight level 10
            lvl_color = "#2aa152" if m.project_level >= 10 else None
            ctk.CTkLabel(self.stats_frame, text=str(m.project_level), text_color=lvl_color).grid(row=row, column=1, padx=10, pady=2, sticky="w")
            
            # Roles individual counts
            for col, role in enumerate(roles_list, start=2):
                count = m.role_counts.get(role, 0)
                ctk.CTkLabel(self.stats_frame, text=str(count)).grid(row=row, column=col, padx=10, pady=2, sticky="w")

    def refresh_schedules(self):
        for widget in self.timetable_frame.winfo_children():
            widget.destroy()

        # schedules sorted ascending by date
        from datetime import datetime
        def safe_date_parse(date_str):
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                return datetime.min
                
        schedules = sorted(self.data_manager.schedules, key=lambda s: safe_date_parse(s.date))
        total_scheds = len(schedules)
        max_page = max(0, (total_scheds - 1) // self.sched_per_page)
        
        # Ensure page is within bounds
        if self.sched_page > max_page:
            self.sched_page = max_page
            
        self.lbl_page.configure(text=f"Page {self.sched_page + 1}/{max_page + 1 if total_scheds > 0 else 1}")
        
        self.btn_prev.configure(state="normal" if self.sched_page > 0 else "disabled")
        self.btn_next.configure(state="normal" if self.sched_page < max_page else "disabled")

        start_idx = self.sched_page * self.sched_per_page
        end_idx = start_idx + self.sched_per_page
        page_items = schedules[start_idx:end_idx]
        
        members_map = {m.id: m for m in self.data_manager.get_all_members()}
        timeline = self.data_manager.config.get("timeline", {})
        
        # Grid Headers
        ctk.CTkLabel(self.timetable_frame, text="No.", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=5, pady=2)
        ctk.CTkLabel(self.timetable_frame, text="Roles", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, padx=10, pady=2, sticky="w")
        ctk.CTkLabel(self.timetable_frame, text="Time line", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=5, pady=2)
        
        for col, s in enumerate(page_items, start=3):
            ctk.CTkLabel(self.timetable_frame, text=s.date, font=ctk.CTkFont(weight="bold")).grid(row=0, column=col, padx=10, pady=2, sticky="w")
            
        row_ctx = {"idx": 1}
        layout_order = self.data_manager.config.get("layout_order", [])
        
        # Determine actual max speakers dynamically so we can show all generated by user
        max_spk = max([len(s.speakers) for s in page_items], default=0)
        max_backup = max([len(s.backup_speakers) for s in page_items] if any(hasattr(s, 'backup_speakers') for s in page_items) else [0], default=0)

        def add_gui_row(role_label, role_key, role_type="standard", spk_idx=0):
            r_idx = row_ctx["idx"]
            no_text = str(r_idx) if role_type != "backup" else "Backup Speaker"
            ctk.CTkLabel(self.timetable_frame, text=no_text).grid(row=r_idx, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.timetable_frame, text=role_label, font=ctk.CTkFont(weight="bold")).grid(row=r_idx, column=1, padx=10, pady=2, sticky="w")
            time_txt = str(timeline.get(role_key, "")) if role_type != "backup" else ""
            ctk.CTkLabel(self.timetable_frame, text=time_txt).grid(row=r_idx, column=2, padx=5, pady=2)
            
            for col, s in enumerate(page_items, start=3):
                name_txt = ""
                if role_type == "standard":
                    m_id = s.roles.get(role_key)
                    if m_id and m_id in members_map:
                        name_txt = members_map[m_id].name
                elif role_type == "speaker":
                    if spk_idx < len(s.speakers):
                        sp = s.speakers[spk_idx]
                        m_id = sp.get("member_id")
                        passed = " (Passed)" if sp.get("passed") else ""
                        if m_id and m_id in members_map:
                            m = members_map[m_id]
                            name_txt = f"{m.name} (P{m.project_level + 1}){passed}".strip()
                elif role_type == "evaluator":
                    if spk_idx < len(s.speakers):
                        sp = s.speakers[spk_idx]
                        e_id = sp.get("evaluator_id")
                        if e_id and e_id in members_map:
                            name_txt = members_map[e_id].name
                elif role_type == "backup":
                    if hasattr(s, 'backup_speakers') and spk_idx < len(s.backup_speakers):
                        m_id = s.backup_speakers[spk_idx]
                        if m_id and m_id in members_map:
                            m = members_map[m_id]
                            name_txt = f"{m.name} (P{m.project_level + 1})"
                
                ctk.CTkLabel(self.timetable_frame, text=name_txt).grid(row=r_idx, column=col, padx=10, pady=2, sticky="w")
                
            row_ctx["idx"] += 1

        if layout_order:
            for item in layout_order:
                r_type = item.get("type")
                if r_type == "role":
                    r_key = item.get("key")
                    add_gui_row(r_key, r_key, "standard")
                elif r_type == "speaker":
                    s_idx = item.get("idx", 0)
                    if s_idx < max_spk:
                        add_gui_row(f"Speaker {s_idx+1}", "Speaker", "speaker", s_idx)
                elif r_type == "evaluator":
                    e_idx = item.get("idx", 0)
                    if e_idx < max_spk:
                        add_gui_row("Evaluator", "Evaluator", "evaluator", e_idx)
        else:
            # Fallback if no layout order
            non_speaker_roles = [r for r in self.data_manager.config.get("roles", []) if r != "Speaker" and r != "Evaluator"]
            for role in non_speaker_roles:
                add_gui_row(role, role)
            for i in range(max_spk):
                add_gui_row(f"Speaker {i+1}", "Speaker", "speaker", i)
                add_gui_row("Evaluator", "Evaluator", "evaluator", i)
            
        # Draw a separator line
        sep = ctk.CTkFrame(self.timetable_frame, height=2, fg_color="gray")
        sep.grid(row=row_ctx["idx"], column=0, columnspan=10, sticky="ew", pady=10)
        row_ctx["idx"] += 1
            
        for i in range(max_backup):
            add_gui_row(f"Backup {i+1}" if max_backup > 1 else "Backup Speaker", "Backup Speaker", "backup", i)

class MembersView(BaseView):
    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header_frame, text="Members Management", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w")
        
        btn_add = ctk.CTkButton(header_frame, text="+ Add Member", command=self.open_add_dialog)
        btn_add.grid(row=0, column=1, sticky="e")

        # List Frame
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.list_frame.grid_columnconfigure(0, weight=2)
        self.list_frame.grid_columnconfigure(1, weight=2)
        self.list_frame.grid_columnconfigure(2, weight=1)
        self.list_frame.grid_columnconfigure(3, weight=1)
        
        self.refresh_view()

    def refresh_view(self):
        # Clear list
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        # Table headers
        headers = ["Name", "Email", "Status", "Actions"]
        for col, text in enumerate(headers):
            lbl = ctk.CTkLabel(self.list_frame, text=text, font=ctk.CTkFont(weight="bold"))
            lbl.grid(row=0, column=col, padx=10, pady=5, sticky="w")

        members = self.data_manager.get_all_members()
        for row, member in enumerate(members, start=1):
            ctk.CTkLabel(self.list_frame, text=member.name).grid(row=row, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.list_frame, text=member.email).grid(row=row, column=1, padx=10, pady=5, sticky="w")
            
            # Status badge
            color = "#2aa152" if member.status == "Active" else "gray"
            ctk.CTkLabel(self.list_frame, text=member.status, text_color=color).grid(row=row, column=2, padx=10, pady=5, sticky="w")

            # Actions
            actions_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            actions_frame.grid(row=row, column=3, padx=10, pady=5, sticky="w")
            
            edit_btn = ctk.CTkButton(actions_frame, text="Edit", width=60, command=lambda m=member: self.open_edit_dialog(m))
            edit_btn.pack(side="left", padx=5)
            
            del_btn = ctk.CTkButton(actions_frame, text="Delete", width=60, fg_color="#cf4456", hover_color="#8f212f", command=lambda m=member.id: self.delete_member(m))
            del_btn.pack(side="left", padx=5)

    def delete_member(self, m_id):
        self.data_manager.delete_member(m_id)
        self.refresh_view()

    def open_add_dialog(self):
        self._open_dialog("Add Member")

    def open_edit_dialog(self, member):
        self._open_dialog("Edit Member", member)

    def _open_dialog(self, title, member=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("400x350")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(dialog, text="Name:").grid(row=0, column=0, padx=20, pady=20, sticky="e")
        name_entry = ctk.CTkEntry(dialog)
        name_entry.grid(row=0, column=1, padx=20, pady=20, sticky="ew")
        if member: name_entry.insert(0, member.name)

        ctk.CTkLabel(dialog, text="Email:").grid(row=1, column=0, padx=20, pady=10, sticky="e")
        email_entry = ctk.CTkEntry(dialog)
        email_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        if member: email_entry.insert(0, member.email)

        ctk.CTkLabel(dialog, text="Status:").grid(row=2, column=0, padx=20, pady=10, sticky="e")
        status_var = ctk.StringVar(value=member.status if member else "Active")
        status_menu = ctk.CTkOptionMenu(dialog, values=["Active", "Leave"], variable=status_var)
        status_menu.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        def save():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            status = status_var.get()
            if not name:
                return
            if member:
                self.data_manager.update_member(member.id, name, email, status)
            else:
                self.data_manager.add_member(name, email, status)
            self.refresh_view()
            dialog.destroy()

        btn_save = ctk.CTkButton(dialog, text="Save", command=save)
        btn_save.grid(row=3, column=0, columnspan=2, pady=30)

class ScheduleView(BaseView):
    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header_frame, text="Schedule Management", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w")
        
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        
        btn_export = ctk.CTkButton(btn_frame, text="Export to Excel", fg_color="#2aa152", hover_color="#1d7a3d", command=self.export_to_excel)
        btn_export.pack(side="left", padx=5)
        
        btn_add = ctk.CTkButton(btn_frame, text="+ Add Session", command=self.open_add_dialog)
        btn_add.pack(side="left", padx=5)

        # List Frame
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.list_frame.grid_columnconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(1, weight=4)
        self.list_frame.grid_columnconfigure(2, weight=1)
        
        self.refresh_view()

    def refresh_view(self):
        # Clear list
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        headers = ["Date", "Assigned Roles", "Actions"]
        for col, text in enumerate(headers):
            lbl = ctk.CTkLabel(self.list_frame, text=text, font=ctk.CTkFont(weight="bold"))
            lbl.grid(row=0, column=col, padx=10, pady=5, sticky="w")

        # Sort the schedules by Date before enumerating
        from datetime import datetime
        def safe_date_parse(date_str):
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                return datetime.min

        schedules = sorted(self.data_manager.schedules, key=lambda s: safe_date_parse(s.date))
        members_map = {m.id: m.name for m in self.data_manager.get_all_members()}
        
        for row, sched in enumerate(reversed(schedules), start=1):
            ctk.CTkLabel(self.list_frame, text=sched.date, font=ctk.CTkFont(weight="bold")).grid(row=row, column=0, padx=10, pady=5, sticky="nw")
            
            # Format roles
            roles_txt = []
            for role, m_id in sched.roles.items():
                if m_id:
                    m_name = members_map.get(m_id, "Unknown")
                    roles_txt.append(f"{role}: {m_name}")
            
            if sched.speakers:
                roles_txt.append("--- Speakers ---")
                for i, sp in enumerate(sched.speakers, 1):
                    m_name = members_map.get(sp.get("member_id"), "Unknown")
                    status = "(Passed)" if sp.get("passed") else "(Not Passed)"
                    roles_txt.append(f"Speaker {i}: {m_name} {status}")
                    
            lbl_roles = ctk.CTkLabel(self.list_frame, text="\n".join(roles_txt), justify="left")
            lbl_roles.grid(row=row, column=1, padx=10, pady=5, sticky="nw")
            
            # Actions
            actions_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            actions_frame.grid(row=row, column=2, padx=10, pady=5, sticky="nw")
            
            btn_edit = ctk.CTkButton(actions_frame, text="Edit", width=60, command=lambda s=sched: self.open_edit_dialog(s))
            btn_edit.pack(side="left", padx=5)

    def export_to_excel(self):
        try:
            import pandas as pd
            import tkinter.filedialog as fd
            
            filepath = fd.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")], title="Save Schedule Export")
            if not filepath:
                return
                
            from datetime import datetime
            def safe_date_parse(date_str):
                try:
                    return datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    return datetime.min
                    
            members_map = {m.id: m for m in self.data_manager.get_all_members()}
            timeline = self.data_manager.config.get("timeline", {})
            schedules = sorted(self.data_manager.schedules, key=lambda s: safe_date_parse(s.date))
            
            data = []
            row_ctx = {"idx": 1}
            layout_order = self.data_manager.config.get("layout_order", [])
            max_spk = max([len(s.speakers) for s in schedules], default=0)
            max_backup = max([len(s.backup_speakers) for s in schedules] if any(hasattr(s, 'backup_speakers') for s in schedules) else [0], default=0)

            def add_row(role_label, role_key, role_type="standard", spk_idx=0):
                r_idx = row_ctx["idx"]
                row = {
                    "No.": r_idx if role_type != "backup" else "Backup Speaker",
                    "Roles": role_label,
                    "Time line": timeline.get(role_key, "") if role_type != "backup" else ""
                }
                if role_type != "backup":
                    row_ctx["idx"] += 1
                
                for s in schedules:
                    if role_type == "standard":
                        m_id = s.roles.get(role_key)
                        row[s.date] = members_map[m_id].name if m_id and m_id in members_map else ""
                    elif role_type == "speaker":
                        if spk_idx < len(s.speakers):
                            sp = s.speakers[spk_idx]
                            m_id = sp.get("member_id")
                            passed = " (Passed)" if sp.get("passed") else ""
                            if m_id and m_id in members_map:
                                m = members_map[m_id]
                                row[s.date] = f"{m.name} (P{m.project_level + 1}){passed}".strip()
                            else:
                                row[s.date] = ""
                        else:
                            row[s.date] = ""
                    elif role_type == "evaluator":
                        if spk_idx < len(s.speakers):
                            sp = s.speakers[spk_idx]
                            e_id = sp.get("evaluator_id")
                            row[s.date] = members_map[e_id].name if e_id and e_id in members_map else ""
                        else:
                            row[s.date] = ""
                    elif role_type == "backup":
                        if hasattr(s, 'backup_speakers') and spk_idx < len(s.backup_speakers):
                            m_id = s.backup_speakers[spk_idx]
                            if m_id and m_id in members_map:
                                m = members_map[m_id]
                                row[s.date] = f"{m.name} (P{m.project_level + 1})"
                            else:
                                row[s.date] = ""
                        else:
                            row[s.date] = ""
                data.append(row)

            if layout_order:
                for item in layout_order:
                    r_type = item.get("type")
                    if r_type == "role":
                        r_key = item.get("key")
                        add_row(r_key, r_key, "standard")
                    elif r_type == "speaker":
                        s_idx = item.get("idx", 0)
                        if s_idx < max_spk:
                            add_row(f"Speaker {s_idx+1}", "Speaker", "speaker", s_idx)
                    elif r_type == "evaluator":
                        e_idx = item.get("idx", 0)
                        if e_idx < max_spk:
                            add_row("Evaluator", "Evaluator", "evaluator", e_idx)
            else:
                non_speaker_roles = [r for r in self.data_manager.config.get("roles", []) if r != "Speaker" and r != "Evaluator"]
                for role in non_speaker_roles:
                    add_row(role, role)
                for i in range(max_spk):
                    add_row(f"Speaker {i+1}", "Speaker", "speaker", i)
                    add_row("Evaluator", "Evaluator", "evaluator", i)
                
            for i in range(max_backup):
                add_row(f"Backup {i+1}" if max_backup > 1 else "Backup Speaker", "Backup Speaker", "backup", i)
                
            df = pd.DataFrame(data)
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Schedules')
                
                # Apply basic styling
                workbook = writer.book
                worksheet = writer.sheets['Schedules']
                
                from openpyxl.styles import Font, PatternFill, Alignment
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="002060", end_color="002060", fill_type="solid") # Dark blue
                alignment = Alignment(horizontal="center", vertical="center")
                
                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = alignment
                    
                # Adjust column widths
                for col in worksheet.columns:
                    max_length = 0
                    column = col[0].column_letter
                    for cell in col:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(cell.value)
                        except:
                            pass
                    adjusted_width = (max_length + 2)
                    worksheet.column_dimensions[column].width = max_length
            
            print(f"Exported successfully to {filepath}")
        except Exception as e:
            print(f"Failed to export to excel: {e}")

    def open_add_dialog(self):
        self._open_schedule_dialog("Add Session & Assign Roles")

    def open_edit_dialog(self, schedule):
        self._open_schedule_dialog("Edit Session", schedule)

    def _open_schedule_dialog(self, title, schedule=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("700x700")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.grid_columnconfigure(1, weight=1)
        dialog.grid_rowconfigure(2, weight=1)

        import datetime
        today = datetime.datetime.now().strftime("%Y-%m-%d")

        # Top area for date and Auto-Suggest
        top_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        top_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(top_frame, text="Date:").grid(row=0, column=0, padx=(0, 10), pady=10, sticky="e")
        date_entry = ctk.CTkEntry(top_frame)
        date_entry.grid(row=0, column=1, pady=10, sticky="ew")
        if schedule:
            date_entry.insert(0, schedule.date)
        else:
            date_entry.insert(0, today)
            
        def auto_suggest():
            num_spk = self.data_manager.config.get("num_speakers", 2)
            num_bak = self.data_manager.config.get("num_backup_speakers", 1)
            suggestions = self.data_manager.suggest_roles(num_spk, num_bak)
            
            for role, mem_or_list in suggestions.items():
                if role in role_vars:
                    if mem_or_list:
                        member_str = f"{mem_or_list.name} ({mem_or_list.email})"
                    else:
                        member_str = "None"
                    role_vars[role]["var"].set(member_str)
                elif role == "Speaker":
                    for i in range(len(speaker_rows)):
                        if i < len(mem_or_list):
                            mem = mem_or_list[i]
                            sp_str = f"{mem.name} ({mem.email})"
                            speaker_rows[i]["var"].set(sp_str)
                        else:
                            speaker_rows[i]["var"].set("None")
                elif role == "Evaluator":
                    for i in range(len(speaker_rows)):
                        if i < len(mem_or_list):
                            mem = mem_or_list[i]
                            if mem:
                                ev_str = f"{mem.name} ({mem.email})"
                                speaker_rows[i]["eval_var"].set(ev_str)
                            else:
                                speaker_rows[i]["eval_var"].set("None")
                        else:
                            speaker_rows[i]["eval_var"].set("None")
                elif role == "Backup Speaker":
                    for i in range(len(backup_rows)):
                        if i < len(mem_or_list):
                            mem = mem_or_list[i]
                            bk_str = f"{mem.name} ({mem.email})"
                            backup_rows[i]["var"].set(bk_str)
                        else:
                            backup_rows[i]["var"].set("None")

        btn_suggest = ctk.CTkButton(top_frame, text="Auto-Suggest Roles", command=auto_suggest, fg_color="#3498db", hover_color="#2980b9")
        btn_suggest.grid(row=0, column=2, padx=(10, 0), pady=10, sticky="e")

        # Build dictionary to lookup members by formatted string easily
        members = self.data_manager.get_all_members()
        active_members = [m for m in members if m.status == "Active"]
        base_member_options = ["None"] + [f"{m.name} ({m.email})" for m in active_members]
        member_lookup_str = {f"{m.name} ({m.email})": m.id for m in members}
        member_lookup_id_to_str = {m.id: f"{m.name} ({m.email})" for m in members}

        # Scrollable area for Roles
        roles_frame = ctk.CTkScrollableFrame(dialog)
        roles_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)
        roles_frame.grid_columnconfigure(1, weight=1)
        
        role_vars = {}
        idx = 0
        non_speaker_roles = [r for r in self.data_manager.config.get("roles", []) if r != "Speaker"]
        
        for role in non_speaker_roles:
            ctk.CTkLabel(roles_frame, text=f"{role}:").grid(row=idx, column=0, padx=10, pady=10, sticky="e")
            # Set default if editing
            default_val = "None"
            if schedule and role in schedule.roles and schedule.roles[role]:
                default_val = member_lookup_id_to_str.get(schedule.roles[role], "None")
                
            var = ctk.StringVar(value=default_val)
            cb = ctk.CTkOptionMenu(roles_frame, values=base_member_options, variable=var)
            cb.grid(row=idx, column=1, padx=10, pady=10, sticky="ew")
            
            role_vars[role] = dict(var=var, cbox=cb)
            idx += 1

        # Dynamic Speakers section
        ctk.CTkLabel(roles_frame, text="--- Speakers (Pick paired Evaluator) ---", font=ctk.CTkFont(weight="bold")).grid(row=idx, column=0, columnspan=2, pady=(20, 10))
        idx += 1
        
        speakers_container = ctk.CTkFrame(roles_frame, fg_color="transparent")
        speakers_container.grid(row=idx, column=0, columnspan=2, sticky="ew")
        speakers_container.grid_columnconfigure(1, weight=1)
        speakers_container.grid_columnconfigure(3, weight=1)
        idx += 1
        
        speaker_rows = []
        
        def add_speaker_row(member_id=None, passed=False, evaluator_id=None):
            r_idx = len(speaker_rows)
            ctk.CTkLabel(speakers_container, text=f"Speaker {r_idx + 1}:").grid(row=r_idx, column=0, padx=5, pady=5, sticky="e")
            
            default_val = member_lookup_id_to_str.get(member_id, "None") if member_id else "None"
            var = ctk.StringVar(value=default_val)
            cb = ctk.CTkOptionMenu(speakers_container, values=base_member_options, variable=var, width=150)
            cb.grid(row=r_idx, column=1, padx=5, pady=5, sticky="ew")
            
            ctk.CTkLabel(speakers_container, text=f"Evaluator:").grid(row=r_idx, column=2, padx=5, pady=5, sticky="e")
            
            eval_default = member_lookup_id_to_str.get(evaluator_id, "None") if evaluator_id else "None"
            eval_var = ctk.StringVar(value=eval_default)
            eval_cb = ctk.CTkOptionMenu(speakers_container, values=base_member_options, variable=eval_var, width=150)
            eval_cb.grid(row=r_idx, column=3, padx=5, pady=5, sticky="ew")
            
            pass_var = ctk.BooleanVar(value=passed)
            chk = ctk.CTkCheckBox(speakers_container, text="Passed", variable=pass_var)
            chk.grid(row=r_idx, column=4, padx=10, pady=5, sticky="w")
            
            speaker_rows.append({"var": var, "pass_var": pass_var, "cbox": cb, "chk": chk, "eval_var": eval_var, "eval_cb": eval_cb})

        # Load existing speakers or default 1 empty slot
        if schedule and schedule.speakers:
            for sp in schedule.speakers:
                add_speaker_row(sp.get("member_id"), sp.get("passed"), sp.get("evaluator_id"))
        else:
            num_spk = self.data_manager.config.get("num_speakers", 2)
            for _ in range(num_spk):
                add_speaker_row()
            
        btn_add_spk = ctk.CTkButton(roles_frame, text="+ Add Speaker Slot", fg_color="gray", command=lambda: add_speaker_row())
        btn_add_spk.grid(row=idx, column=0, columnspan=2, pady=10)
        idx += 1

        # Backup Speakers section
        ctk.CTkLabel(roles_frame, text="--- Backup Speakers ---", font=ctk.CTkFont(weight="bold")).grid(row=idx, column=0, columnspan=2, pady=(20, 10))
        idx += 1
        
        backup_container = ctk.CTkFrame(roles_frame, fg_color="transparent")
        backup_container.grid(row=idx, column=0, columnspan=2, sticky="ew")
        backup_container.grid_columnconfigure(1, weight=1)
        idx += 1
        
        backup_rows = []
        
        def add_backup_row(member_id=None):
            r_idx = len(backup_rows)
            ctk.CTkLabel(backup_container, text=f"Backup {r_idx + 1}:").grid(row=r_idx, column=0, padx=10, pady=5, sticky="e")
            
            default_val = member_lookup_id_to_str.get(member_id, "None") if member_id else "None"
            var = ctk.StringVar(value=default_val)
            cb = ctk.CTkOptionMenu(backup_container, values=base_member_options, variable=var)
            cb.grid(row=r_idx, column=1, padx=10, pady=5, sticky="ew")
            
            backup_rows.append({"var": var, "cbox": cb})

        # Load existing backup speakers
        if hasattr(schedule, 'backup_speakers') and schedule and schedule.backup_speakers:
            for m_id in schedule.backup_speakers:
                add_backup_row(m_id)
        else:
            num_backup = self.data_manager.config.get("num_backup_speakers", 1)
            for _ in range(num_backup):
                add_backup_row()

        btn_add_bk = ctk.CTkButton(roles_frame, text="+ Add Backup Slot", fg_color="gray", command=lambda: add_backup_row())
        btn_add_bk.grid(row=idx, column=0, columnspan=2, pady=10)

        def save():
            date = date_entry.get().strip()
            if not date:
                return
            
            assigned_roles = {}
            for role, data in role_vars.items():
                sel_member = data["var"].get()
                m_id = member_lookup_str.get(sel_member, None) if sel_member != "None" else None
                assigned_roles[role] = m_id
                
            assigned_speakers = []
            for sp_data in speaker_rows:
                sel_member = sp_data["var"].get()
                m_id = member_lookup_str.get(sel_member, None) if sel_member != "None" else None
                
                sel_eval = sp_data["eval_var"].get()
                e_id = member_lookup_str.get(sel_eval, None) if sel_eval != "None" else None
                
                if m_id:
                    assigned_speakers.append({
                        "member_id": m_id,
                        "passed": sp_data["pass_var"].get(),
                        "evaluator_id": e_id
                    })
                    
            assigned_backups = []
            for bk_data in backup_rows:
                sel_member = bk_data["var"].get()
                m_id = member_lookup_str.get(sel_member, None) if sel_member != "None" else None
                if m_id:
                    assigned_backups.append(m_id)
                
            import tkinter.messagebox as messagebox
            all_selected_ids = []
            for role, m_id in assigned_roles.items():
                if m_id: all_selected_ids.append(m_id)
            for sp in assigned_speakers:
                if sp["member_id"]: all_selected_ids.append(sp["member_id"])
                if sp["evaluator_id"]: all_selected_ids.append(sp["evaluator_id"])
            for b_id in assigned_backups:
                if b_id: all_selected_ids.append(b_id)
                
            has_duplicates = len(all_selected_ids) != len(set(all_selected_ids))
            if has_duplicates:
                proceed = messagebox.askyesno(
                    "Duplicate Members Found",
                    "A member has been assigned to multiple roles in this session.\n\nAre you sure you want to proceed?"
                )
                if not proceed:
                    return

            if schedule:
                self.data_manager.update_schedule(schedule.id, date, assigned_roles, assigned_speakers, assigned_backups)
            else:
                self.data_manager.add_schedule(date, assigned_roles, assigned_speakers, assigned_backups)
                
            self.refresh_view()
            # Also refresh dashboard since project levels might have changed
            if isinstance(self.master, ctk.CTkFrame):
                for child in self.master.winfo_children():
                    if isinstance(child, BaseView) and hasattr(child, "refresh_view"):
                        child.refresh_view()
            dialog.destroy()

        btn_save = ctk.CTkButton(dialog, text="Save Session", command=save, fg_color="#2aa152", hover_color="#1d7a3d")
        btn_save.grid(row=3, column=0, columnspan=2, pady=30)

class NotesView(BaseView):
    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header_frame, text="Notes & Events", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, sticky="w")
        
        btn_add = ctk.CTkButton(header_frame, text="+ Add Note", command=self.open_add_dialog)
        btn_add.grid(row=0, column=1, sticky="e")

        # List Frame
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.list_frame.grid_columnconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(1, weight=3)
        self.list_frame.grid_columnconfigure(2, weight=2)
        self.list_frame.grid_columnconfigure(3, weight=1)
        
        self.refresh_view()

    def refresh_view(self):
        # Clear list
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        headers = ["Date", "Note", "Linked Member(s)", "Actions"]
        for col, text in enumerate(headers):
            lbl = ctk.CTkLabel(self.list_frame, text=text, font=ctk.CTkFont(weight="bold"))
            lbl.grid(row=0, column=col, padx=10, pady=5, sticky="w")

        notes = self.data_manager.notes
        members_map = {m.id: m.name for m in self.data_manager.get_all_members()}
        
        for row, note in enumerate(reversed(notes), start=1):
            ctk.CTkLabel(self.list_frame, text=note.date).grid(row=row, column=0, padx=10, pady=5, sticky="w")
            
            # Content can be long, so we wrap it
            lbl_content = ctk.CTkLabel(self.list_frame, text=note.content, justify="left", wraplength=350)
            lbl_content.grid(row=row, column=1, padx=10, pady=5, sticky="w")
            
            linked_names = [members_map.get(m_id, "Unknown") for m_id in (note.member_ids or [])]
            member_names_str = ", ".join(linked_names) if linked_names else "-"
            
            lbl_members = ctk.CTkLabel(self.list_frame, text=member_names_str, justify="left", wraplength=200)
            lbl_members.grid(row=row, column=2, padx=10, pady=5, sticky="w")

            actions_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            actions_frame.grid(row=row, column=3, padx=10, pady=5, sticky="w")
            
            del_btn = ctk.CTkButton(actions_frame, text="Delete", width=60, fg_color="#cf4456", hover_color="#8f212f", command=lambda n=note.id: self.delete_note(n))
            del_btn.pack(side="left", padx=5)

    def delete_note(self, n_id):
        self.data_manager.delete_note(n_id)
        self.refresh_view()

    def open_add_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Note")
        dialog.geometry("500x500")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.grid_columnconfigure(1, weight=1)
        dialog.grid_rowconfigure(2, weight=1)

        import datetime
        today = datetime.datetime.now().strftime("%Y-%m-%d")

        ctk.CTkLabel(dialog, text="Date:").grid(row=0, column=0, padx=20, pady=20, sticky="e")
        date_entry = ctk.CTkEntry(dialog)
        date_entry.grid(row=0, column=1, padx=20, pady=20, sticky="ew")
        date_entry.insert(0, today)

        ctk.CTkLabel(dialog, text="Content:").grid(row=1, column=0, padx=20, pady=10, sticky="ne")
        content_box = ctk.CTkTextbox(dialog, height=100)
        content_box.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(dialog, text="Link Members:").grid(row=2, column=0, padx=20, pady=10, sticky="ne")
        
        # Multi-select list
        members = self.data_manager.get_all_members()
        active_members = sorted([m for m in members if m.status == "Active"], key=lambda m: m.name)
        
        member_list_frame = ctk.CTkScrollableFrame(dialog, height=120)
        member_list_frame.grid(row=2, column=1, padx=20, pady=10, sticky="nsew")
        
        self.member_vars = {}
        for m in active_members:
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(member_list_frame, text=f"{m.name} ({m.email})", variable=var)
            cb.pack(anchor="w", pady=2, padx=5)
            self.member_vars[m.id] = var

        def save():
            date = date_entry.get().strip()
            content = content_box.get("1.0", "end-1c").strip()
            
            selected_member_ids = [m_id for m_id, var in self.member_vars.items() if var.get()]

            if not date or not content:
                return
                
            self.data_manager.add_note(date, content, selected_member_ids)
            self.refresh_view()
            dialog.destroy()

        btn_save = ctk.CTkButton(dialog, text="Save Note", command=save)
        btn_save.grid(row=3, column=0, columnspan=2, pady=20)
