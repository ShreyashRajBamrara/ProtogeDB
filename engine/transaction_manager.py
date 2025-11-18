# engine/transaction_manager.py
import os
import shutil
import json
from datetime import datetime

# Define STORAGE_DIR here to avoid circular imports
STORAGE_DIR = "storage"

# By design: staging_mode == True means every write goes to storage/temp/<db>/...
_staging_mode = True

# Log file relative to STORAGE_DIR
_LOG_DIR = "logs"
_LOG_FILE = "transactions.log"

def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def init_for_db(db_name=None):
    """Ensure temp and log directories exist for the given DB."""
    if not db_name:
        return
    temp_db_path = os.path.join(STORAGE_DIR, "temp", db_name)
    _ensure_dir(temp_db_path)
    log_dir = os.path.join(STORAGE_DIR, _LOG_DIR)
    _ensure_dir(log_dir)

def set_staging_mode(on: bool):
    """Enable or disable staging (temporary writes)."""
    global _staging_mode
    _staging_mode = bool(on)

def is_staging():
    return _staging_mode

def get_target_path(permanent_path):
    """
    Given an absolute path in the permanent storage (e.g. storage/company/A/users.json),
    return the path where writes should actually go (temp path if staging enabled).
    """
    if not _staging_mode:
        return permanent_path

    # Expect permanent_path contains STORAGE_DIR; create equivalent under STORAGE_DIR/temp/
    normalized = os.path.normpath(permanent_path)
    storage_norm = os.path.normpath(STORAGE_DIR)
    if not normalized.startswith(storage_norm):
        # If user passed a path outside STORAGE_DIR, return as-is
        return permanent_path

    # Replace STORAGE_DIR/... with STORAGE_DIR/temp/...
    rel = os.path.relpath(normalized, storage_norm)
    temp_path = os.path.join(storage_norm, "temp", rel)
    temp_dir = os.path.dirname(temp_path)
    _ensure_dir(temp_dir)
    return temp_path

def _append_log_line(line: str):
    log_dir = os.path.join(STORAGE_DIR, _LOG_DIR)
    _ensure_dir(log_dir)
    log_path = os.path.join(log_dir, _LOG_FILE)
    timestamp = datetime.utcnow().isoformat() + "Z"
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {line}\n")

def commit(db_name=None, user="unknown"):
    """
    Merge all files under storage/temp/<db_name>/ into storage/<db_name>/ (overwrite),
    then remove the temp folder and write a commit log.
    """
    if not db_name:
        return {"status": "error", "message": "No database specified for commit."}

    temp_db_path = os.path.join(STORAGE_DIR, "temp", db_name)
    perm_db_path = os.path.join(STORAGE_DIR, db_name)

    if not os.path.exists(temp_db_path):
        _append_log_line(f"COMMIT (no-op) by user={user} db={db_name}")
        return {"status": "no-op", "message": "No staged changes to commit."}

    # Ensure permanent directory exists
    _ensure_dir(perm_db_path)

    # Walk temp and copy files to permanent storage (preserve dirs). Overwrite existing.
    for root, dirs, files in os.walk(temp_db_path):
        rel_root = os.path.relpath(root, temp_db_path)
        target_root = os.path.join(perm_db_path, rel_root) if rel_root != "." else perm_db_path
        _ensure_dir(target_root)
        for fname in files:
            src = os.path.join(root, fname)
            dst = os.path.join(target_root, fname)
            # Use atomic replace: copy then os.replace
            temp_copy = dst + ".tmp"
            shutil.copy2(src, temp_copy)
            os.replace(temp_copy, dst)

    # Remove temp directory after successful merge
    shutil.rmtree(temp_db_path)

    # Log commit
    _append_log_line(f"COMMIT by user={user} db={db_name}")
    return {"status": "ok", "message": f"Committed staged changes for database '{db_name}'."}

def rollback(db_name=None, user="unknown"):
    """
    Remove all staged changes for db (delete storage/temp/<db_name>/).
    """
    if not db_name:
        return {"status": "error", "message": "No database specified for rollback."}
    
    temp_db_path = os.path.join(STORAGE_DIR, "temp", db_name)
    if os.path.exists(temp_db_path):
        shutil.rmtree(temp_db_path)
        _append_log_line(f"ROLLBACK by user={user} db={db_name}")
        return {"status": "ok", "message": f"Rolled back to safe state '{db_name}'."}
    else:
        _append_log_line(f"ROLLBACK (no-op) by user={user} db={db_name}")
        return {"status": "no-op", "message": "No committed stage to rollback."}