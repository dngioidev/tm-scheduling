import json
import os
import uuid
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional

@dataclass
class Member:
    id: str
    name: str
    email: str
    status: str  # "Active", "Leave"
    role_counts: Dict[str, int]
    project_level: int = 0  # 0 to 10

@dataclass
class Note:
    id: str
    date: str
    content: str
    member_ids: List[str] = None  # optionally link multiple members

    def __post_init__(self):
        if self.member_ids is None:
            self.member_ids = []

@dataclass
class SpeakerDetail:
    member_id: str
    passed: bool
    evaluator_id: str = None

@dataclass
class Schedule:
    id: str
    date: str
    roles: Dict[str, str]  # Role name -> Member ID (for non-speaker roles)
    speakers: List[Dict] = None # List of {"member_id": str, "passed": bool, "evaluator_id": str}
    backup_speakers: List[str] = None
    
    def __post_init__(self):
        if self.speakers is None:
            self.speakers = []
        if self.backup_speakers is None:
            self.backup_speakers = []

DEFAULT_CONFIG = {
    "num_speakers": 2,
    "num_backup_speakers": 2,
    "roles": [
        "Toast Master",
        "Table Tonic",
        "Topic Master",
        "Table topic",
        "Uh Ah counter",
        "Timer",
        "GE"
    ],
    "layout_order": [
        {"type": "role", "key": "Toast Master"},
        {"type": "role", "key": "Table Tonic"},
        {"type": "speaker", "idx": 0},
        {"type": "evaluator", "idx": 0},
        {"type": "speaker", "idx": 1},
        {"type": "evaluator", "idx": 1},
        {"type": "role", "key": "Topic Master"},
        {"type": "role", "key": "Table topic"},
        {"type": "role", "key": "Uh Ah counter"},
        {"type": "role", "key": "Timer"},
        {"type": "role", "key": "GE"}
    ],
    "timeline": {
        "Toastmaster": 2,
        "Table Topics Master": 15,
        "Speaker": 10,
        "Evaluator": 3,
        "General Evaluator": 5,
        "Ah-Counter": 1,
        "Timer": 1
    }
}

class DataManager:
    def __init__(self, data_dir: str = "."):
        self.data_dir = data_dir
        self.members_file = os.path.join(data_dir, "members.json")
        self.schedules_file = os.path.join(data_dir, "schedules.json")
        self.notes_file = os.path.join(data_dir, "notes.json")
        self.config_file = os.path.join(data_dir, "config.json")
        
        # In-memory storage
        self.members: Dict[str, Member] = {}
        self.schedules: List[Schedule] = []
        self.notes: List[Note] = []
        self.config: Dict = {}
        
        self.load_data()

    def _ensure_file(self, filepath: str, default_data):
        if not os.path.exists(filepath):
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(default_data, f, indent=2)

    def load_data(self):
        self._ensure_file(self.config_file, DEFAULT_CONFIG)
        self._ensure_file(self.members_file, {})
        self._ensure_file(self.schedules_file, [])
        self._ensure_file(self.notes_file, [])

        with open(self.config_file, "r", encoding="utf-8") as f:
            self.config = json.load(f)
            # Ensure keys exist
            for key, val in DEFAULT_CONFIG.items():
                if key not in self.config:
                    self.config[key] = val
            if "timeline" not in self.config:
                self.config["timeline"] = DEFAULT_CONFIG["timeline"]

        with open(self.members_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            for m_id, m_data in data.items():
                self.members[m_id] = Member(**m_data)

        with open(self.schedules_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.schedules = [Schedule(**s) for s in data]

        with open(self.notes_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.notes = []
            for n in data:
                # Handle old single member_id
                if "member_id" in n:
                    member_id = n.pop("member_id")
                    if member_id:
                        n["member_ids"] = [member_id]
                    else:
                        n["member_ids"] = []
                self.notes.append(Note(**n))

    def save_members(self):
        data = {m_id: asdict(m) for m_id, m in self.members.items()}
        with open(self.members_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def save_schedules(self):
        data = [asdict(s) for s in self.schedules]
        with open(self.schedules_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def save_notes(self):
        data = [asdict(n) for n in self.notes]
        with open(self.notes_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def save_config(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2)

    # --- Member Operations ---
    def add_member(self, name: str, email: str, status: str = "Active", project_level: int = 0) -> Member:
        m_id = str(uuid.uuid4())
        role_counts = {role: 0 for role in self.config.get("roles", [])}
        member = Member(id=m_id, name=name, email=email, status=status, role_counts=role_counts, project_level=project_level)
        self.members[m_id] = member
        self.save_members()
        return member

    def update_member(self, m_id: str, name: str, email: str, status: str, project_level: int = None):
        if m_id in self.members:
            self.members[m_id].name = name
            self.members[m_id].email = email
            self.members[m_id].status = status
            if project_level is not None:
                self.members[m_id].project_level = project_level
            self.save_members()

    def delete_member(self, m_id: str):
        if m_id in self.members:
            del self.members[m_id]
            self.save_members()

    def get_all_members(self) -> List[Member]:
        return list(self.members.values())

    # --- Note Operations ---
    def add_note(self, date: str, content: str, member_ids: List[str] = None) -> Note:
        n_id = str(uuid.uuid4())
        if member_ids is None:
            member_ids = []
        note = Note(id=n_id, date=date, content=content, member_ids=member_ids)
        self.notes.append(note)
        self.save_notes()
        return note

    def delete_note(self, n_id: str):
        self.notes = [n for n in self.notes if n.id != n_id]
        self.save_notes()

    # --- Schedule Operations ---
    def add_schedule(self, date: str, roles: Dict[str, str], speakers: List[Dict] = None, backup_speakers: List[str] = None) -> Schedule:
        s_id = str(uuid.uuid4())
        if speakers is None:
            speakers = []
        if backup_speakers is None:
            backup_speakers = []
            
        schedule = Schedule(id=s_id, date=date, roles=roles, speakers=speakers, backup_speakers=backup_speakers)
        self.schedules.append(schedule)
        
        # update role counts for members (non-speakers)
        for role_name, m_id in roles.items():
            if m_id and m_id in self.members:
                if role_name not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts[role_name] = 0
                self.members[m_id].role_counts[role_name] += 1
                
        # update role counts for speakers and increment project level if passed
        for speaker_data in speakers:
            m_id = speaker_data.get("member_id")
            passed = speaker_data.get("passed", False)
            e_id = speaker_data.get("evaluator_id")
            
            if m_id and m_id in self.members:
                if "Speaker" not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts["Speaker"] = 0
                self.members[m_id].role_counts["Speaker"] += 1
                
                if passed and self.members[m_id].project_level < 10:
                    self.members[m_id].project_level += 1
                    
            if e_id and e_id in self.members:
                if "Evaluator" not in self.members[e_id].role_counts:
                    self.members[e_id].role_counts["Evaluator"] = 0
                self.members[e_id].role_counts["Evaluator"] += 1
                    
        # update role counts for backup speakers
        for m_id in backup_speakers:
            if m_id and m_id in self.members:
                if "Backup Speaker" not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts["Backup Speaker"] = 0
                self.members[m_id].role_counts["Backup Speaker"] += 1
        
        self.save_schedules()
        self.save_members()
        return schedule
        
    def update_schedule(self, s_id: str, date: str, roles: Dict[str, str], speakers: List[Dict] = None, backup_speakers: List[str] = None):
        """ Update an existing schedule and manage the role stats. """
        # Find the old schedule
        old_sched_idx = None
        for i, s in enumerate(self.schedules):
            if s.id == s_id:
                old_sched_idx = i
                break
                
        if old_sched_idx is None:
            return None
            
        old_sched = self.schedules[old_sched_idx]
        
        # Un-apply old schedule stats
        for role_name, m_id in old_sched.roles.items():
            if m_id and m_id in self.members:
                if self.members[m_id].role_counts.get(role_name, 0) > 0:
                    self.members[m_id].role_counts[role_name] -= 1
                    
        for speaker_data in old_sched.speakers:
            m_id = speaker_data.get("member_id")
            passed = speaker_data.get("passed", False)
            e_id = speaker_data.get("evaluator_id")
            
            if m_id and m_id in self.members:
                if self.members[m_id].role_counts.get("Speaker", 0) > 0:
                    self.members[m_id].role_counts["Speaker"] -= 1
                # To perfectly rollback project level without breaking history is tricky, but let's do simple subtract
                # if they haven't maxed out or passed previously in complex ways
                if passed and self.members[m_id].project_level > 0:
                    self.members[m_id].project_level -= 1
                    
            if e_id and e_id in self.members:
                if self.members[e_id].role_counts.get("Evaluator", 0) > 0:
                    self.members[e_id].role_counts["Evaluator"] -= 1
                    
        if hasattr(old_sched, 'backup_speakers') and old_sched.backup_speakers:
            for m_id in old_sched.backup_speakers:
                if m_id and m_id in self.members:
                    if self.members[m_id].role_counts.get("Backup Speaker", 0) > 0:
                        self.members[m_id].role_counts["Backup Speaker"] -= 1
                    
        # Apply new schedule
        if speakers is None:
            speakers = []
        if backup_speakers is None:
            backup_speakers = []
            
        self.schedules[old_sched_idx].date = date
        self.schedules[old_sched_idx].roles = roles
        self.schedules[old_sched_idx].speakers = speakers
        self.schedules[old_sched_idx].backup_speakers = backup_speakers
        
        # update role counts for members (non-speakers)
        for role_name, m_id in roles.items():
            if m_id and m_id in self.members:
                if role_name not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts[role_name] = 0
                self.members[m_id].role_counts[role_name] += 1
                
        # update role counts for speakers and increment project level if passed
        for speaker_data in speakers:
            m_id = speaker_data.get("member_id")
            passed = speaker_data.get("passed", False)
            e_id = speaker_data.get("evaluator_id")
            
            if m_id and m_id in self.members:
                if "Speaker" not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts["Speaker"] = 0
                self.members[m_id].role_counts["Speaker"] += 1
                
                if passed and self.members[m_id].project_level < 10:
                    self.members[m_id].project_level += 1
                    
            if e_id and e_id in self.members:
                if "Evaluator" not in self.members[e_id].role_counts:
                    self.members[e_id].role_counts["Evaluator"] = 0
                self.members[e_id].role_counts["Evaluator"] += 1
                    
        for m_id in backup_speakers:
            if m_id and m_id in self.members:
                if "Backup Speaker" not in self.members[m_id].role_counts:
                    self.members[m_id].role_counts["Backup Speaker"] = 0
                self.members[m_id].role_counts["Backup Speaker"] += 1
                    
        self.save_schedules()
        self.save_members()
        return self.schedules[old_sched_idx]

    def suggest_roles(self, num_speakers=1, num_backup=1) -> Dict[str, any]:
        import random
        suggestions = {}
        active_members = [m for m in self.members.values() if m.status == "Active"]
        
        if not active_members:
            return suggestions
            
        # To avoid assigning the same person multiple roles in one session
        assigned_members = set()
        
        roles_to_assign = self.config.get("roles", []).copy()
        
        # 1. First assign speakers (they must have project < 10)
        spk_list = []
        # Sort by speaker role_count, then random to break ties fairly
        speaker_candidates = sorted(
            [m for m in active_members if m.project_level < 10], 
            key=lambda m: (m.role_counts.get("Speaker", 0), random.random())
        )
        for member in speaker_candidates:
            if member.id not in assigned_members:
                spk_list.append(member)
                assigned_members.add(member.id)
                if len(spk_list) >= num_speakers: 
                    break
        suggestions["Speaker"] = spk_list

        # Random fallback if constrained: just take active members who haven't been assigned
        while len(spk_list) < num_speakers:
            fallback = [m for m in active_members if m.id not in assigned_members]
            if not fallback: break
            member = random.choice(fallback)
            spk_list.append(member)
            assigned_members.add(member.id)
        
        # 2. Assign strictly matching Evaluator distinct to each speaker
        eval_list = []
        for speaker in suggestions.get("Speaker", []):
            eval_candidates = [m for m in active_members if m.id not in assigned_members and m.project_level > speaker.project_level]
            
            # Tie break evaluators randomly amongst the lowest count
            eval_candidates = sorted(eval_candidates, key=lambda m: (m.role_counts.get("Evaluator", 0), random.random()))
            
            assigned_eval = None
            if eval_candidates:
                assigned_eval = eval_candidates[0]
            else:
                # Fallback: strictly random unassigned member if NO member has higher project lvl
                fallback = [m for m in active_members if m.id not in assigned_members]
                if fallback:
                    assigned_eval = random.choice(fallback)
                    
            if assigned_eval:
                eval_list.append(assigned_eval)
                assigned_members.add(assigned_eval.id)
            else:
                # Absolute fallback if we run out of members
                eval_list.append(None)
                
        suggestions["Evaluator"] = eval_list

        # 3. Assign other roles
        other_roles = [r for r in roles_to_assign if r not in ["Speaker", "Evaluator"]]
        for role in other_roles:
            role_candidates = [m for m in active_members if m.id not in assigned_members]
            role_candidates = sorted(role_candidates, key=lambda m: (m.role_counts.get(role, 0), random.random()))
            
            if role_candidates:
                assigned_members.add(role_candidates[0].id)
                suggestions[role] = role_candidates[0]
            else:
                suggestions[role] = None

        # 4. Assign Backup Speakers
        bak_list = []
        bak_candidates = [m for m in active_members if m.id not in assigned_members and m.project_level < 10]
        bak_candidates = sorted(bak_candidates, key=lambda m: (m.role_counts.get("Backup Speaker", 0), random.random()))
        
        for member in bak_candidates:
            bak_list.append(member)
            assigned_members.add(member.id)
            if len(bak_list) >= num_backup:
                break

        # Fallback if constrained
        while len(bak_list) < num_backup:
            fallback = [m for m in active_members if m.id not in assigned_members and m.project_level < 10]
            if not fallback: break
            member = random.choice(fallback)
            bak_list.append(member)
            assigned_members.add(member.id)
                
        suggestions["Backup Speaker"] = bak_list
        return suggestions

if __name__ == "__main__":
    # Setup test data
    dm = DataManager()
    if not dm.members:
        dm.add_member("John Doe", "john@example.com")
        dm.add_member("Jane Smith", "jane@example.com")
        print("Created test members.")
    print(f"Members: {len(dm.members)}")
