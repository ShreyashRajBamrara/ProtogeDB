# GUI/functions.py
from engine import database_manager as dbm
from engine import group_manager as gm
from engine import table_manager as tm
from engine import operations as op

# --- Database operations ---

def create_database(name):
    try:
        dbm.create_database(name)
        return True
    except Exception as e:
        print("Error creating DB:", e)
        return False

def list_databases():
    dbm.init_metadata()
    metadata = dbm.load_json(dbm.METADATA_FILE)
    if not metadata:
        return []
    return list(metadata["databases"].keys())

def list_groups(db_name):
    dbm.use_database(db_name)
    groups = []
    dbm.init_metadata()
    metadata = dbm.load_json(dbm.METADATA_FILE)
    db_info = metadata["databases"].get(db_name, {})
    if db_info:
        groups = list(db_info.get("groups", {}).keys())
    return groups

# --- Table operations ---

def create_table(db_name, table_name, columns):
    dbm.use_database(db_name)
    attrs = [(col, "text", None) for col in columns]
    try:
        tm.create_table(f"{table_name}", attrs)
        return True
    except Exception as e:
        print("Error creating table:", e)
        return False

def list_tables(db_name, group_name):
    dbm.use_database(db_name)
    return tm.list_tables(group_name) or []

def describe_table(group_table_name):
    return tm.describe_table(group_table_name, return_attrs=True)

# --- Row operations ---

def insert_row(db_name, table_name, row_data):
    try:
        op.insert_row(f"{table_name}", row_data)
        return True
    except Exception as e:
        print("Insert error:", e)
        return False

def update_rows(db_name, table_name, set_data, condition=None):
    try:
        op.update_rows(f"{table_name}", set_data, condition)
        return True
    except Exception as e:
        print("Update error:", e)
        return False

def delete_rows(db_name, table_name, condition=None):
    try:
        op.delete_rows(f"{table_name}", condition)
        return True
    except Exception as e:
        print("Delete error:", e)
        return False
