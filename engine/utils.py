# engine/utils.py
import os
import json

def safe_create_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, 'r') as f:
        return json.load(f)

def save_json(path, data):
    dir_name = os.path.dirname(path)
    safe_create_dir(dir_name)
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

def remove_file(path):
    if os.path.exists(path):
        os.remove(path)
