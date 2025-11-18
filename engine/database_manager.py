# engine/database_manager.py
import os
import shutil
from engine.utils import safe_create_dir, load_json, save_json, remove_file

# Define STORAGE_DIR here as well for consistency
STORAGE_DIR = "storage"
METADATA_FILE = os.path.join(STORAGE_DIR, "metadata.json")
USERS_FILE = os.path.join(STORAGE_DIR, "users.json")
current_db = None
current_user = None  # Track logged-in user

def set_current_db(name):
    global current_db
    current_db = name
    # Initialize transaction manager for this database
    from engine.transaction_manager import init_for_db
    init_for_db(name)

def get_current_db():
    return current_db

def set_current_user(username):
    global current_user
    current_user = username

def get_current_user():
    return current_user

def init_metadata():
    from engine.transaction_manager import get_target_path
    metadata_path = get_target_path(METADATA_FILE)
    if load_json(metadata_path) is None:
        save_json(metadata_path, {"databases": {}})

def init_users():
    """Initialize users file if it doesn't exist"""
    from engine.transaction_manager import get_target_path
    users_path = get_target_path(USERS_FILE)
    if load_json(users_path) is None:
        save_json(users_path, {})

def create_database(name, groups=[]):
    from engine.transaction_manager import get_target_path
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    if name in metadata["databases"]:
        print(f"Database '{name}' already exists.")
        return False
    
    # Set current user as owner FIRST
    owner = get_current_user() or "system"
    
    db_path = os.path.join(STORAGE_DIR, name)
    safe_create_dir(get_target_path(db_path))
    db_groups = {}
    for g in groups:
        group_path = os.path.join(db_path, g)
        safe_create_dir(get_target_path(group_path))
        db_groups[g] = []
    
    # Create database with owner set
    metadata["databases"][name] = {
        "groups": db_groups,
        "owner": owner,
        "permissions": {owner: ["read", "write", "delete"]},
        "created_at": get_current_timestamp()
    }
    save_json(metadata_path, metadata)
    
    # NOW call use_database - permission check will pass because user is owner
    set_current_db(name)
    return True

def use_database(name):
    from engine.transaction_manager import get_target_path
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    if name not in metadata["databases"]:
        print(f"Database '{name}' does not exist.")
        return False
    
    # Check if current user has permission to access this database
    current_user = get_current_user()
    if current_user:
        db_info = metadata["databases"][name]
        owner = db_info.get("owner")
        permissions = db_info.get("permissions", {})
        
        # Allow access if user is owner or has read permission
        if owner != current_user and current_user not in permissions:
            print(f"Access denied: You don't have permission to access database '{name}'")
            return False
    
    set_current_db(name)
    print(f"Database Selected: {name}")
    return True

def list_databases():
    from engine.transaction_manager import get_target_path
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    current_user = get_current_user()
    if not current_user:
        print("Not logged in. Showing all databases:")
        for db in metadata["databases"]:
            print(f"  {db}")
        return
    
    print("Your accessible databases:")
    accessible_found = False
    for db_name, db_info in metadata["databases"].items():
        owner = db_info.get("owner", "unknown")
        permissions = db_info.get("permissions", {})
        
        if owner == current_user:
            print(f"  {db_name} (Owner)")
            accessible_found = True
        elif current_user in permissions:
            perms = permissions[current_user]
            print(f"  {db_name} (Access: {', '.join(perms)})")
            accessible_found = True
    
    if not accessible_found:
        print("  No accessible databases found.")

def drop_database(name):
    from engine.transaction_manager import get_target_path
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    if name not in metadata["databases"]:
        print(f"Database '{name}' does not exist.")
        return False
    
    # Check if current user is the owner
    current_user = get_current_user()
    db_info = metadata["databases"][name]
    owner = db_info.get("owner")
    
    if current_user != owner:
        print(f"Access denied: Only the owner can drop database '{name}'")
        return False
    
    db_path = os.path.join(STORAGE_DIR, name)
    if os.path.exists(db_path):
        shutil.rmtree(db_path)
    
    del metadata["databases"][name]
    save_json(metadata_path, metadata)
    print(f"Database '{name}' dropped successfully.")
    return True

def commit_transaction(user="unknown"):
    """Commit staged changes for current database"""
    from engine.transaction_manager import commit
    
    # Use current username if available, otherwise use provided user
    current_username = get_current_user()
    if current_username:
        user = current_username
        
    return commit(get_current_db(), user)

def rollback_transaction(user="unknown"):
    """Rollback staged changes for current database"""
    from engine.transaction_manager import rollback
    
    # Use current username if available
    current_username = get_current_user()
    if current_username:
        user = current_username
        
    return rollback(get_current_db(), user)

def check_database_permission(db_name, required_permission):
    """Check if current user has required permission for database"""
    from engine.transaction_manager import get_target_path
    
    current_user = get_current_user()
    if not current_user:
        print("Not logged in.")
        return False
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name not in metadata["databases"]:
        print(f"Database '{db_name}' does not exist.")
        return False
    
    db_info = metadata["databases"][db_name]
    
    # Owner has all permissions
    if db_info.get("owner") == current_user:
        return True
    
    # Check user permissions
    permissions = db_info.get("permissions", {}).get(current_user, [])
    
    # Special case: delete_only permission allows delete operations but not other writes
    if required_permission == "delete" and "delete_only" in permissions:
        return True
        
    return required_permission in permissions

def get_database_owner(db_name):
    """Get the owner of a database"""
    from engine.transaction_manager import get_target_path
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name in metadata["databases"]:
        return metadata["databases"][db_name].get("owner")
    return None

def get_current_timestamp():
    """Get current timestamp in ISO format"""
    from datetime import datetime
    return datetime.now().isoformat()

# User management functions (delegated to user_manager, but kept here for backward compatibility)
def make_user(username, password, email):
    from engine.user_manager import make_user as create_user
    return create_user(username, password, email)

def login_user(username, password):
    from engine.user_manager import login_user as user_login
    return user_login(username, password)

def logout_user():
    from engine.user_manager import logout_user as user_logout
    return user_logout()

def give_permissions(db_name, target_user, permissions):
    from engine.user_manager import give_permissions as grant_perms
    return grant_perms(db_name, target_user, permissions)

def revoke_access(db_name, target_user):
    from engine.user_manager import revoke_access as revoke_perms
    return revoke_perms(db_name, target_user)

def list_all_users():
    from engine.user_manager import list_users
    return list_users()

def list_database_permissions(db_name):
    from engine.user_manager import list_permissions
    return list_permissions(db_name)

def delete_user_account(username, password, email):
    from engine.user_manager import delete_user
    return delete_user(username, password, email)