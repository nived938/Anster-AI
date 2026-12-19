"""plugins/smart_home.py — multi-device Tuya / Smart Life room & device controller."""
from __future__ import annotations

from memory.config_manager import get_plugin_setting

PLUGIN = {
    "name": "smart_home",
    "default_enabled": False,
    "label": "Smart Home",
    "summary": "Lists and switches any Tuya/Smart Life device in your home by name.",
    "description": "List Tuya smart-home devices or turn a named device on/off.",
    "setup": ["Configure your Tuya data centre, API Key, and Secret in Plugin Settings -> Smart Home."],
    "job": "more",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["list", "on", "off"]},
            "device": {"type": "STRING", "description": "Device name or ID."},
        },
        "required": ["action"],
    },
}

PLUGIN_SETTINGS = {
    "namespace": "smart_home",
    "title": "Smart Home",
    "fields": [
        {"key": "region", "label": "Tuya data centre (eu/us/in/cn/sg)", "type": "text", "default": "eu"},
        {"key": "api_key", "label": "Tuya API Key", "type": "text"},
        {"key": "api_secret", "label": "Tuya API Secret", "type": "password", "secret": True},
        {"key": "device_id", "label": "Any one Tuya device ID (optional)", "type": "text", "default": ""},
    ],
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        import tinytuya
        p = parameters or {}
        action = str(p.get("action") or "list").strip().lower()
        key = str(get_plugin_setting("smart_home", "api_key", "") or "").strip()
        sec = str(get_plugin_setting("smart_home", "api_secret", "") or "").strip()
        reg = str(get_plugin_setting("smart_home", "region", "eu") or "eu").strip()
        seed = str(get_plugin_setting("smart_home", "device_id", "") or "").strip()
        if not (key and sec):
            return "Configure Tuya credentials in Plugin Settings -> Smart Home."
        cloud = tinytuya.Cloud(apiRegion=reg, apiKey=key, apiSecret=sec, apiDeviceID=seed)
        devs = cloud.getdevices() or []
        if action == "list":
            if not devs:
                return "No Tuya devices returned."
            return "Devices: " + ", ".join(str(d.get("name") or d.get("id")) for d in devs[:20])
        target = str(p.get("device") or "").strip().casefold()
        match = next((d for d in devs if target in str(d.get("name", "")).casefold() or target == str(d.get("id", "")).casefold()), None)
        if not match:
            return f"Could not find smart device '{p.get('device')}'."
        did = match["id"]
        cloud.sendcommand(did, {"commands": [{"code": "switch_1", "value": action == "on"}]})
        return f"Turned '{match.get('name', did)}' {action}."
    except Exception as e:
        return f"Smart Home error: {e}"
