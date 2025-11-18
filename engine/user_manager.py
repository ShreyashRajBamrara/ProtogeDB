# engine/user_manager.py
import os
import json
from datetime import datetime
from engine.utils import load_json, save_json
from engine.database_manager import STORAGE_DIR, USERS_FILE, METADATA_FILE, get_current_user, set_current_user
from engine.transaction_manager import get_target_path

def hash_password(password):
    """Simple password hashing (use bcrypt in production)"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

def make_user(username, password, email):
    """Create a new user"""
    init_users()
    users_path = get_target_path(USERS_FILE)
    users = load_json(users_path)
    
    if username in users:
        return False, "User already exists"
    
    users[username] = {
        "password_hash": hash_password(password),
        "email": email,
        "created_at": datetime.now().isoformat(),
        "role": "user"
    }
    
    save_json(users_path, users)
    return True, f"User '{username}' created successfully"

def login_user(username, password):
    """Authenticate user"""
    init_users()
    users_path = get_target_path(USERS_FILE)
    users = load_json(users_path)
    
    if username not in users:
        return False, "User not found"
    
    if not verify_password(password, users[username]["password_hash"]):
        return False, "Invalid password"
    
    set_current_user(username)
    return True, f"Logged in as '{username}'"

def logout_user():
    """Logout current user"""
    set_current_user(None)
    return True, "Logged out successfully"

def give_permissions(db_name, target_user, permissions):
    """Grant permissions to user for database"""
    current_user = get_current_user()
    if not current_user:
        return False, "Not logged in"
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name not in metadata["databases"]:
        return False, f"Database '{db_name}' not found"
    
    # Check if current user is owner
    db_info = metadata["databases"][db_name]
    if db_info.get("owner") != current_user:
        return False, "Only database owner can grant permissions"
    
    # Validate permissions
    valid_perms = ["read", "write", "delete_only"]
    for perm in permissions:
        if perm not in valid_perms:
            return False, f"Invalid permission: {perm}. Valid: {valid_perms}"
    
    # Initialize permissions if not exists
    if "permissions" not in db_info:
        db_info["permissions"] = {}
    
    db_info["permissions"][target_user] = permissions
    save_json(metadata_path, metadata)
    return True, f"Permissions {permissions} granted to '{target_user}' for '{db_name}'"

def revoke_access(db_name, target_user):
    """Revoke all access from user for database"""
    current_user = get_current_user()
    if not current_user:
        return False, "Not logged in"
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name not in metadata["databases"]:
        return False, f"Database '{db_name}' not found"
    
    db_info = metadata["databases"][db_name]
    if db_info.get("owner") != current_user:
        return False, "Only database owner can revoke permissions"
    
    if "permissions" in db_info and target_user in db_info["permissions"]:
        del db_info["permissions"][target_user]
        save_json(metadata_path, metadata)
        return True, f"Access revoked for '{target_user}' from '{db_name}'"
    
    return False, f"User '{target_user}' has no access to '{db_name}'"

def list_users():
    """List all users"""
    init_users()
    users_path = get_target_path(USERS_FILE)
    users = load_json(users_path)
    
    if not users:
        print("No users found")
        return
    
    print("Users:")
    for username, info in users.items():
        print(f"  {username} ({info['email']}) - Created: {info['created_at'][:10]}")

def list_permissions(db_name):
    """List permissions for a database"""
    current_user = get_current_user()
    if not current_user:
        print("Not logged in")
        return
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name not in metadata["databases"]:
        print(f"Database '{db_name}' not found")
        return
    
    db_info = metadata["databases"][db_name]
    owner = db_info.get("owner", "unknown")
    permissions = db_info.get("permissions", {})
    
    print(f"Database: {db_name}")
    print(f"Owner: {owner}")
    print("Permissions:")
    for user, perms in permissions.items():
        print(f"  {user}: {', '.join(perms)}")

def delete_user(username, password, email):
    """Delete a user (admin function)"""
    current_user = get_current_user()
    if not current_user:
        return False, "Not logged in"
    
    init_users()
    users_path = get_target_path(USERS_FILE)
    users = load_json(users_path)
    
    if username not in users:
        return False, "User not found"
    
    # Verify credentials for deletion
    user_info = users[username]
    if not verify_password(password, user_info["password_hash"]):
        return False, "Invalid password for deletion"
    
    if user_info["email"] != email:
        return False, "Email verification failed"
    
    # Remove user from all database permissions
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    for db_name, db_info in metadata["databases"].items():
        if "permissions" in db_info and username in db_info["permissions"]:
            del db_info["permissions"][username]
    
    save_json(metadata_path, metadata)
    
    # Delete user
    del users[username]
    save_json(users_path, users)
    
    # If deleted user is current user, logout
    if current_user == username:
        logout_user()
    
    return True, f"User '{username}' deleted successfully"

def init_users():
    """Initialize users file if it doesn't exist"""
    users_path = get_target_path(USERS_FILE)
    if load_json(users_path) is None:
        save_json(users_path, {})

def init_metadata():
    """Initialize metadata file if it doesn't exist"""
    metadata_path = get_target_path(METADATA_FILE)
    if load_json(metadata_path) is None:
        save_json(metadata_path, {"databases": {}})

def check_permission(db_name, required_permission):
    """Check if current user has required permission for database"""
    current_user = get_current_user()
    if not current_user:
        return False
    
    init_metadata()
    metadata_path = get_target_path(METADATA_FILE)
    metadata = load_json(metadata_path)
    
    if db_name not in metadata["databases"]:
        return False
    
    db_info = metadata["databases"][db_name]
    
    # Owner has all permissions
    if db_info.get("owner") == current_user:
        return True
    
    # Check user permissions
    permissions = db_info.get("permissions", {}).get(current_user, [])
    return required_permission in permissions