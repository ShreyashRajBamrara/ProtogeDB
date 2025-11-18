# engine/index_manager.py
import os
from engine.utils import save_json, load_json
from engine.database_manager import STORAGE_DIR, get_current_db, get_current_user, check_database_permission
from engine.transaction_manager import get_target_path, init_for_db

def create_index(group_table_name, column_name):
    db = get_current_db()
    if not db:
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Access denied: You don't have write permission for database '{db}'")
        return False
    
    init_for_db(db)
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
        return False
    
    index = {}
    for idx, row in enumerate(table_data["rows"]):
        val = row[column_name]
        index.setdefault(str(val), []).append(idx)
    
    index_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}_{column_name}_index.json")
    target_index_file = get_target_path(index_file)
    save_json(target_index_file, index)
    return True

def drop_index(group_table_name, column_name):
    db = get_current_db()
    if not db:
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Access denied: You don't have write permission for database '{db}'")
        return False
    
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    index_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}_{column_name}_index.json")
    target_index_file = get_target_path(index_file)
    
    # Remove from both locations
    removed = False
    if os.path.exists(target_index_file):
        os.remove(target_index_file)
        removed = True
    if os.path.exists(index_file):
        os.remove(index_file)
        removed = True
    
    return removed

def list_indexes(group_table_name):
    db = get_current_db()
    if not db:
        return
    
    # Check if user has read permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "read"):
        print(f"Access denied: You don't have read permission for database '{db}'")
        return
    
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    target_group_path = get_target_path(group_path)
    
    indexes = []
    
    # Check temp location
    if os.path.exists(target_group_path):
        temp_indexes = [f.replace(f"{table_name}_","").replace("_index.json","") 
                       for f in os.listdir(target_group_path) if f.startswith(f"{table_name}_") and f.endswith("_index.json")]
        indexes.extend(temp_indexes)
    
    # Check permanent location and avoid duplicates
    if os.path.exists(group_path):
        perm_indexes = [f.replace(f"{table_name}_","").replace("_index.json","") 
                       for f in os.listdir(group_path) if f.startswith(f"{table_name}_") and f.endswith("_index.json")]
        indexes.extend([idx for idx in perm_indexes if idx not in indexes])
    
    for col in indexes:
        print(col)