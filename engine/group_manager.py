# engine/group_manager.py
import os
from engine.utils import safe_create_dir
from engine.database_manager import STORAGE_DIR, get_current_db

def create_group(group_name):
    db = get_current_db()
    if not db:
        return
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    safe_create_dir(group_path)

def list_groups():
    db = get_current_db()
    if not db:
        return
    db_path = os.path.join(STORAGE_DIR, db)
    groups = [d for d in os.listdir(db_path) if os.path.isdir(os.path.join(db_path, d))]
    for g in groups:
        print(g)
