# engine/index_manager.py
import os
from engine.utils import save_json, load_json
from engine.database_manager import STORAGE_DIR, get_current_db

def create_index(group_table_name, column_name):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    table_data = load_json(table_file)
    index = {}
    for idx, row in enumerate(table_data["rows"]):
        val = row[column_name]
        index.setdefault(str(val), []).append(idx)
    index_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}_{column_name}_index.json")
    save_json(index_file, index)

def drop_index(group_table_name, column_name):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    index_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}_{column_name}_index.json")
    if os.path.exists(index_file):
        os.remove(index_file)

def list_indexes(group_table_name):
    db = get_current_db()
    if not db:
        return
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    indexes = [f.replace(f"{table_name}_","").replace("_index.json","") 
               for f in os.listdir(group_path) if f.startswith(f"{table_name}_") and f.endswith("_index.json")]
    for col in indexes:
        print(col)
