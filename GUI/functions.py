# GUI/functions.py
import os
import shutil
from engine import database_manager as dbm
from engine import group_manager as gm
from engine import table_manager as tm
from engine import operations as op
from engine import transaction_manager as txn

# --- Internal helpers ---

def _load_metadata():
    dbm.init_metadata()
    temp_path = txn.get_target_path(dbm.METADATA_FILE)
    metadata = dbm.load_json(temp_path)
    if not metadata:
        metadata = dbm.load_json(dbm.METADATA_FILE)
    if not metadata:
        metadata = {"databases": {}}
    return metadata

def _save_metadata(metadata):
    dbm.init_metadata()
    target_path = txn.get_target_path(dbm.METADATA_FILE)
    dbm.save_json(target_path, metadata)

# --- Database operations ---

def create_database(name):
    try:
        dbm.create_database(name)
        return True
    except Exception as e:
        print("Error creating DB:", e)
        return False

def use_database(name):
    """Set the active database for subsequent operations."""
    if not name:
        return False
    prev = dbm.get_current_db()
    if prev == name:
        return True
    return dbm.use_database(name)

def get_current_db():
    return dbm.get_current_db()

def list_databases():
    metadata = _load_metadata()
    return sorted(metadata.get("databases", {}).keys())

def list_groups(db_name):
    if not db_name:
        return []
    groups = set()
    metadata = _load_metadata()
    db_info = metadata.get("databases", {}).get(db_name, {})
    groups.update(db_info.get("groups", {}).keys())
    base_db_path = os.path.join(dbm.STORAGE_DIR, db_name)
    temp_db_path = os.path.join(txn.STORAGE_DIR, "temp", db_name)
    for path in (base_db_path, temp_db_path):
        if os.path.isdir(path):
            for entry in os.listdir(path):
                full = os.path.join(path, entry)
                if os.path.isdir(full):
                    groups.add(entry)
    return sorted(groups)

# --- Table operations ---

def create_group(db_name, group_name):
    if not group_name:
        return False
    if not use_database(db_name):
        return False
    return gm.create_group(group_name)

def remove_group(db_name, group_name):
    if not (db_name and group_name):
        return False
    if not use_database(db_name):
        return False
    removed = False
    base_group = os.path.join(dbm.STORAGE_DIR, db_name, group_name)
    temp_group = os.path.join(txn.STORAGE_DIR, "temp", db_name, group_name)
    for path in (temp_group, base_group):
        if os.path.isdir(path):
            shutil.rmtree(path)
            removed = True
    metadata = _load_metadata()
    db_info = metadata.get("databases", {}).get(db_name)
    if db_info and "groups" in db_info and group_name in db_info["groups"]:
        del db_info["groups"][group_name]
        _save_metadata(metadata)
        removed = True
    return removed

def create_table(db_name, group_name, table_name, columns):
    if not (group_name and table_name):
        return False
    if not use_database(db_name):
        return False
    attrs = [(col, "text", None) for col in columns]
    try:
        return tm.create_table(f"{group_name}.{table_name}", attrs)
    except Exception as e:
        print("Error creating table:", e)
        return False

def list_tables(db_name, group_name):
    if not (db_name and group_name):
        return []
    tables = set()
    base_group = os.path.join(dbm.STORAGE_DIR, db_name, group_name)
    temp_group = os.path.join(txn.STORAGE_DIR, "temp", db_name, group_name)
    for path in (base_group, temp_group):
        if os.path.isdir(path):
            for entry in os.listdir(path):
                if entry.endswith(".json"):
                    tables.add(entry[:-5])
    return sorted(tables)

def describe_table(db_name, group_name, table_name):
    if not (group_name and table_name):
        return []
    if not use_database(db_name):
        return []
    return tm.describe_table(f"{group_name}.{table_name}", return_attrs=True) or []

# --- Row operations ---

def insert_row(db_name, group_name, table_name, row_data):
    if not use_database(db_name):
        return False
    try:
        return op.insert_row(f"{group_name}.{table_name}", row_data)
    except Exception as e:
        print("Insert error:", e)
        return False

def update_rows(db_name, group_name, table_name, set_data, condition=None):
    if not use_database(db_name):
        return False
    try:
        return op.update_rows(f"{group_name}.{table_name}", set_data, condition)
    except Exception as e:
        print("Update error:", e)
        return False

def delete_rows(db_name, group_name, table_name, condition=None):
    if not use_database(db_name):
        return False
    try:
        return op.delete_rows(f"{group_name}.{table_name}", condition)
    except Exception as e:
        print("Delete error:", e)
        return False

def select_rows(db_name, group_name, table_name, condition=None):
    if not use_database(db_name):
        return []
    try:
        return op.select_rows(f"{group_name}.{table_name}", condition) or []
    except Exception as e:
        print("Select error:", e)
        return []

def remove_table(db_name, group_name, table_name):
    if not use_database(db_name):
        return False
    return tm.remove_table(f"{group_name}.{table_name}")

def drop_database(db_name):
    if not db_name:
        return False
    return dbm.drop_database(db_name)

def commit_changes():
    db = dbm.get_current_db()
    if not db:
        return {"status": "error", "message": "No database selected."}
    return dbm.commit_transaction()

def rollback_changes():
    db = dbm.get_current_db()
    if not db:
        return {"status": "error", "message": "No database selected."}
    return dbm.rollback_transaction()
