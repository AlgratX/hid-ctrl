from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_DIR = Path(os.environ['LOCALAPPDATA']) / 'HID-CTRL' if os.environ.get('LOCALAPPDATA') else Path.home() / '.hid-ctrl'
PROFILE_FILE = APP_DIR / 'device_profiles.json'
# Read the previous version's profiles only until the new file is saved.
LEGACY_PROFILE_FILE = (Path(os.environ['LOCALAPPDATA']) / 'HID RELAY' if os.environ.get('LOCALAPPDATA') else Path.home() / '.hid-relay') / 'device_profiles.json'


def default_config() -> dict[str, Any]:
    return {'hid_profiles': {}, 'preferences': {'release_on_exit': True}}


def load_config() -> dict[str, Any]:
    result = default_config()
    try:
        source = PROFILE_FILE if PROFILE_FILE.exists() else LEGACY_PROFILE_FILE
        loaded = json.loads(source.read_text(encoding='utf-8'))
        if isinstance(loaded, dict):
            profiles = loaded.get('hid_profiles')
            if isinstance(profiles, dict):
                result['hid_profiles'] = {key: {name: value[name] for name in ('on_hex', 'off_hex') if isinstance(value.get(name), str)} for key, value in profiles.items() if isinstance(value, dict)}
            prefs = loaded.get('preferences')
            if isinstance(prefs, dict) and isinstance(prefs.get('release_on_exit'), bool):
                result['preferences']['release_on_exit'] = prefs['release_on_exit']
    except (OSError, ValueError):
        pass
    return result


def save_config(config: dict[str, Any]) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    temp_file = PROFILE_FILE.with_suffix('.tmp')
    temp_file.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    temp_file.replace(PROFILE_FILE)


def hid_profile_key(device: dict[str, Any]) -> str:
    return f"{int(device.get('vendor_id', 0)):04X}:{int(device.get('product_id', 0)):04X}"
