# engine/database_manager.py
import os
import shutil
from engine.utils import safe_create_dir, load_json, save_json, remove_file

STORAGE_DIR = "storage"
METADATA_FILE = os.path.join(STORAGE_DIR, "metadata.json")
current_db = None

def set_current_db(name):
    global current_db
    current_db = name

def get_current_db():
    return current_db

def init_metadata():
    if load_json(METADATA_FILE) is None:
        save_json(METADATA_FILE, {"databases": {}})

def create_database(name, groups=[]):
    init_metadata()
    metadata = load_json(METADATA_FILE)
    if name in metadata["databases"]:
        return
    db_path = os.path.join(STORAGE_DIR, name)
    safe_create_dir(db_path)
    db_groups = {}
    for g in groups:
        group_path = os.path.join(db_path, g)
        safe_create_dir(group_path)
        db_groups[g] = []
    metadata["databases"][name] = {"groups": db_groups}
    save_json(METADATA_FILE, metadata)
    set_current_db(name)

def use_database(name):
    init_metadata()
    metadata = load_json(METADATA_FILE)
    if name not in metadata["databases"]:
        return
    set_current_db(name)

def list_databases():
    init_metadata()
    metadata = load_json(METADATA_FILE)
    for db in metadata["databases"]:
        print(db)

def drop_database(name):
    init_metadata()
    metadata = load_json(METADATA_FILE)
    if name not in metadata["databases"]:
        return
    db_path = os.path.join(STORAGE_DIR, name)
    if os.path.exists(db_path):
        shutil.rmtree(db_path)
    del metadata["databases"][name]
    save_json(METADATA_FILE, metadata)
