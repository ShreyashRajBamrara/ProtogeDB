# engine/group_manager.py
import os
from engine.utils import safe_create_dir
from engine.database_manager import STORAGE_DIR, get_current_db, get_current_user, check_database_permission
from engine.transaction_manager import get_target_path, init_for_db

def create_group(group_name):
    db = get_current_db()
    if not db:
        return False
    
    # Check if user has write permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "write"):
        print(f"Access denied: You don't have write permission for database '{db}'")
        return False
    
    init_for_db(db)
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    target_group_path = get_target_path(group_path)
    safe_create_dir(target_group_path)
    return True

def list_groups():
    db = get_current_db()
    if not db:
        return
    
    # Check if user has read permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "read"):
        print(f"Access denied: You don't have read permission for database '{db}'")
        return
    
    db_path = os.path.join(STORAGE_DIR, db)
    target_db_path = get_target_path(db_path)
    
    groups = []
    
    # Check temp location
    if os.path.exists(target_db_path):
        temp_groups = [d for d in os.listdir(target_db_path) if os.path.isdir(os.path.join(target_db_path, d))]
        groups.extend(temp_groups)
    
    # Check permanent location and avoid duplicates
    if os.path.exists(db_path):
        perm_groups = [d for d in os.listdir(db_path) if os.path.isdir(os.path.join(db_path, d))]
        groups.extend([g for g in perm_groups if g not in groups])
    
    for g in groups:
        print(g)