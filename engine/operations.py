# engine/operations.py
import os
from engine.utils import load_json, save_json
from engine.database_manager import STORAGE_DIR, get_current_db, get_current_user, check_database_permission
from engine.transaction_manager import get_target_path, init_for_db

def insert_row(group_table_name, row_data):
    db = get_current_db()
    if not db:
        print("Error: No database selected. Use 'USE DATABASE' first.")
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Permission denied: User '{current_user}' does not have write access to database '{db}'")
        return False
    
    init_for_db(db)
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    target_table_file = get_target_path(table_file)
    
    # Load from target location if exists, otherwise from permanent
    if os.path.exists(target_table_file):
        table_data = load_json(target_table_file)
    elif os.path.exists(table_file):
        table_data = load_json(table_file)
    else:
        print(f"Error: Table '{group_table_name}' does not exist.")
        return False
    
    table_data["rows"].append(row_data)
    save_json(target_table_file, table_data)
    return True

def select_rows(group_table_name, condition=None):
    db = get_current_db()
    if not db:
        print("Error: No database selected. Use 'USE DATABASE' first.")
        return []
    
    # Check if user has read permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "read"):
        print(f"Permission denied: User '{current_user}' does not have read access to database '{db}'")
        return []
    
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    target_table_file = get_target_path(table_file)
    
    # Try temp location first, then permanent
    if os.path.exists(target_table_file):
        table_data = load_json(target_table_file)
    elif os.path.exists(table_file):
        table_data = load_json(table_file)
    else:
        print(f"Error: Table '{group_table_name}' does not exist.")
        return []
    
    rows = table_data["rows"]
    if condition:
        rows = [r for r in rows if condition(r)]
    return rows

def update_rows(group_table_name, set_data, condition=None):
    db = get_current_db()
    if not db:
        print("Error: No database selected. Use 'USE DATABASE' first.")
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Permission denied: User '{current_user}' does not have write access to database '{db}'")
        return False
    
    init_for_db(db)
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    target_table_file = get_target_path(table_file)
    
    # Load from target location if exists, otherwise from permanent
    if os.path.exists(target_table_file):
        table_data = load_json(target_table_file)
    elif os.path.exists(table_file):
        table_data = load_json(table_file)
    else:
        print(f"Error: Table '{group_table_name}' does not exist.")
        return False
    
    updated = False
    for row in table_data["rows"]:
        if not condition or condition(row):
            for k, v in set_data.items():
                row[k] = v
            updated = True
    
    if updated:
        save_json(target_table_file, table_data)
    return updated

def delete_rows(group_table_name, condition=None):
    db = get_current_db()
    if not db:
        print("Error: No database selected. Use 'USE DATABASE' first.")
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Permission denied: User '{current_user}' does not have write access to database '{db}'")
        return False
    
    init_for_db(db)
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    target_table_file = get_target_path(table_file)
    
    # Load from target location if exists, otherwise from permanent
    if os.path.exists(target_table_file):
        table_data = load_json(target_table_file)
    elif os.path.exists(table_file):
        table_data = load_json(table_file)
    else:
        print(f"Error: Table '{group_table_name}' does not exist.")
        return False
    
    original_count = len(table_data["rows"])
    table_data["rows"] = [r for r in table_data["rows"] if not (condition and condition(r))]
    
    if len(table_data["rows"]) != original_count:
        save_json(target_table_file, table_data)
        return True
    return False