# engine/table_manager.py
import os
from engine.utils import save_json, load_json
from engine.database_manager import STORAGE_DIR, get_current_db

def create_table(group_table_name, attributes):
    """
    Create a table with given attributes.
    attributes: list of tuples (name, dtype, constraint)
    """
    db = get_current_db()
    if not db:
        print("No database selected.")
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    if not os.path.exists(group_path):
        print(f"Group {group_name} does not exist.")
        return
    table_file = os.path.join(group_path, f"{table_name}.json")
    if os.path.exists(table_file):
        print(f"Table {table_name} already exists.")
        return
    table_data = {
        "attributes": {attr[0]: attr[1] for attr in attributes},  # name -> type
        "rows": []
    }
    save_json(table_file, table_data)

def remove_table(group_table_name):
    """Remove a table"""
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    if os.path.exists(table_file):
        os.remove(table_file)
        print(f"Table {group_table_name} removed successfully.")

def describe_table(group_table_name, return_attrs=False):
    """Return or print table attributes"""
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    if not os.path.exists(table_file):
        print(f"Table {group_table_name} does not exist.")
        return
    table_data = load_json(table_file)
    attrs = list(table_data["attributes"].items())  # list of tuples (name, type)
    if return_attrs:
        return attrs
    for col, dtype in attrs:
        print(f"{col}: {dtype}")

def list_tables(group_name):
    """List all tables in a group"""
    db = get_current_db()
    if not db:
        return
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    if not os.path.exists(group_path):
        print(f"Group {group_name} does not exist.")
        return
    tables = [f.replace(".json", "") for f in os.listdir(group_path) if f.endswith(".json")]
    for t in tables:
        print(t)

def insert_row(group_table_name, row_data):
    """Insert a row into the table using real attribute names"""
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    if not os.path.exists(table_file):
        print(f"Table {group_table_name} does not exist.")
        return
    table_data = load_json(table_file)
    table_data["rows"].append(row_data)
    save_json(table_file, table_data)
