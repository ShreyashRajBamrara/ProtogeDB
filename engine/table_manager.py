# engine/table_manager.py
import os
from engine.utils import save_json, load_json
from engine.database_manager import get_current_db, get_current_user, check_database_permission
from engine.transaction_manager import STORAGE_DIR, get_target_path, init_for_db

def create_table(group_table_name, attributes):
    """
    Create a table with given attributes.
    attributes: list of tuples (name, dtype, constraint)
    """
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
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    
    if not os.path.exists(group_path) and not os.path.exists(get_target_path(group_path)):
        print(f"Error: Group '{group_name}' does not exist in database '{db}'.")
        return False
    
    table_file = os.path.join(group_path, f"{table_name}.json")
    target_table_file = get_target_path(table_file)
    
    if os.path.exists(target_table_file) or os.path.exists(table_file):
        print(f"Error: Table '{table_name}' already exists in group '{group_name}'.")
        return False
    
    table_data = {
        "attributes": {attr[0]: attr[1] for attr in attributes},  # name -> type
        "rows": []
    }
    save_json(target_table_file, table_data)
    return True

def remove_table(group_table_name):
    """Remove a table"""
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
    
    # Remove from both temp and permanent locations
    removed = False
    if os.path.exists(target_table_file):
        os.remove(target_table_file)
        removed = True
    if os.path.exists(table_file):
        os.remove(table_file)
        removed = True
    
    if removed:
        return True
    
    print(f"Error: Table '{group_table_name}' does not exist.")
    return False

def describe_table(group_table_name, return_attrs=False):
    """Return or print table attributes"""
    db = get_current_db()
    if not db:
        if not return_attrs:
            print("Error: No database selected. Use 'USE DATABASE' first.")
        return None
    
    # Check if user has read permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "read"):
        if not return_attrs:
            print(f"Permission denied: User '{current_user}' does not have read access to database '{db}'")
        return None
    
    group_name, table_name = group_table_name.split(".")
    table_name = table_name.replace('"', '')
    table_file = os.path.join(STORAGE_DIR, db, group_name, f"{table_name}.json")
    
    # Try temp location first, then permanent
    target_table_file = get_target_path(table_file)
    if os.path.exists(target_table_file):
        table_data = load_json(target_table_file)
    elif os.path.exists(table_file):
        table_data = load_json(table_file)
    else:
        if not return_attrs:
            print(f"Error: Table '{group_table_name}' does not exist.")
        return None
    
    attrs = list(table_data["attributes"].items())  # list of tuples (name, type)
    if return_attrs:
        return attrs
    
    print(f"Table structure for '{group_table_name}':")
    print("Column Name | Data Type")
    print("----------- | ---------")
    for col, dtype in attrs:
        print(f"{col:11} | {dtype}")
    return attrs

def list_tables(group_name):
    """List all tables in a group"""
    db = get_current_db()
    if not db:
        print("Error: No database selected. Use 'USE DATABASE' first.")
        return
    
    # Check if user has read permission for this database
    current_user = get_current_user()
    if current_user and not check_database_permission(db, "read"):
        print(f"Permission denied: User '{current_user}' does not have read access to database '{db}'")
        return
    
    group_path = os.path.join(STORAGE_DIR, db, group_name)
    target_group_path = get_target_path(group_path)
    
    tables = []
    
    # Check temp location
    if os.path.exists(target_group_path):
        tables.extend([f.replace(".json", "") for f in os.listdir(target_group_path) if f.endswith(".json")])
    
    # Check permanent location and avoid duplicates
    if os.path.exists(group_path):
        permanent_tables = [f.replace(".json", "") for f in os.listdir(group_path) if f.endswith(".json")]
        tables.extend([t for t in permanent_tables if t not in tables])
    
    if not tables:
        print(f"No tables found in group '{group_name}'.")
        return
    
    print(f"Tables in group '{group_name}':")
    for t in tables:
        print(f"  - {t}")

def insert_row(group_table_name, row_data):
    """Insert a row into the table using real attribute names"""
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