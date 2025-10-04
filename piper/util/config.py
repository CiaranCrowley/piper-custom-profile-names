import json
import os

CONFIG_PATH = os.path.expanduser("~/.config/piper/profile_names.json")

def _load_config():
    if not os.path.exists(CONFIG_PATH):
        return {}
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

def _save_config(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(data, f, indent=2)

def get_profile_name(profile, device):
    data = _load_config()
    key = f"{device.id}:{profile.index}"
    return data.get(key)

def set_profile_name(profile, device, name):
    data = _load_config()
    key = f"{device.id}:{profile.index}"
    data[key] = name
    _save_config(data)
