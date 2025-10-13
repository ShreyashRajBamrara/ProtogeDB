# engine/operations.py
import os
from engine.utils import load_json, save_json
from engine.database_manager import STORAGE_DIR, get_current_db

def insert_row(group_table_name, row_data):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    table_data = load_json(table_file)
    table_data["rows"].append(row_data)
    save_json(table_file, table_data)

def select_rows(group_table_name, condition=None):
    db = get_current_db()
    if not db:
        return []
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    table_data = load_json(table_file)
    rows = table_data["rows"]
    if condition:
        rows = [r for r in rows if condition(r)]
    return rows

def update_rows(group_table_name, set_data, condition=None):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    table_data = load_json(table_file)
    for row in table_data["rows"]:
        if not condition or condition(row):
            for k,v in set_data.items():
                row[k] = v
    save_json(table_file, table_data)

def delete_rows(group_table_name, condition=None):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    table_data = load_json(table_file)
    table_data["rows"] = [r for r in table_data["rows"] if not (condition and condition(r))]
    save_json(table_file, table_data)
