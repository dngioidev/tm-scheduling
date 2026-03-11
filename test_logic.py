import os
from data_manager import DataManager

def test_logic():
    print("Testing DataManager Logic...")
    
    # Initialize in a test directory
    test_dir = "./test_data"
    os.makedirs(test_dir, exist_ok=True)
    dm = DataManager(test_dir)
    
    # 1. Test Members CRUD
    print("\n--- Test Members CRUD ---")
    m1 = dm.add_member("Alice Test", "alice@test.com")
    m2 = dm.add_member("Bob Test", "bob@test.com")
    print(f"Added members: {m1.name}, {m2.name}")
    
    dm.update_member(m1.id, "Alice Updated", "alice.updated@test.com", "Active")
    print(f"Updated Alice: {dm.members[m1.id].name}")
    
    # 2. Test Notes CRUD
    print("\n--- Test Notes CRUD ---")
    n1 = dm.add_note("2024-01-01", "Bob did a great job today", [m2.id])
    print(f"Added note: {n1.content} linked to {dm.members[n1.member_ids[0]].name if n1.member_ids else 'None'}")
    
    # 3. Test Auto-Suggest Logic & Scheduling
    print("\n--- Test Auto-Suggest & Scheduling ---")
    suggestions = dm.suggest_roles()
    print("Suggestions (before any schedule):")
    for r, m in suggestions.items():
        if isinstance(m, list):
            names = ", ".join([im.name if im else 'None' for im in m])
            print(f"  {r}: {names}")
        elif m:
            print(f"  {r}: {m.name} ({m.role_counts.get(r, 0)} times)")
        else:
            print(f"  {r}: None")
    
    # Assign some roles and save
    new_schedule_roles = {
        "Toastmaster": m1.id
    }
    speakers = [{"member_id": m2.id, "passed": True}]
    
    s1 = dm.add_schedule("2024-01-15", new_schedule_roles, speakers)
    print(f"Added Schedule for 2024-01-15: {s1.roles} with speakers: {s1.speakers}")
    
    print("\nMember stats after schedule:")
    print(f"Alice Toastmaster count: {dm.members[m1.id].role_counts['Toastmaster']}")
    print(f"Bob Speaker count: {dm.members[m2.id].role_counts['Speaker']}")
    print(f"Bob Project Level: {dm.members[m2.id].project_level}")
    
    # Suggest again
    suggestions2 = dm.suggest_roles()
    print("\nSuggestions (after schedule):")
    for r, m in suggestions2.items():
        if isinstance(m, list):
            names = ", ".join([im.name if im else 'None' for im in m])
            print(f"  {r}: {names}")
        elif m:
            print(f"  {r}: {m.name} ({m.role_counts.get(r, 0)} times)")
        else:
            print(f"  {r}: None")
        
    print("\nAll logic tests printed successfully.")

if __name__ == "__main__":
    test_logic()
