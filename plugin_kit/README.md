# Writing Your Own JARVIS Plugin

A plugin adds a new tool to JARVIS. It is a single `.py` file with a plain literal
`PLUGIN` dict and a `run(parameters, player=None, session_memory=None) -> str`
function.

## Rules

1. **No Qt widgets on worker threads:** call thread-safe methods on `player`
   (`write_log`, `show_content`, `show_quiz`, `show_review`, `show_video`, `show_visual`).
2. **Use JARVIS's AI helper:** `from core.plugin_api import ask` — no extra API keys.
3. **Return quickly and never raise:** catch errors and return a short sentence.
   Put long-running work on a background `threading.Thread`.
4. **Settings:** declare `PLUGIN_SETTINGS` and read values via
   `memory.config_manager.get_plugin_setting(name, key)`.
5. **Confirmations:** wrap irreversible actions with `core.confirm.request(...)`
   (or `core.phonegate.ask(...)` when invoked from the phone).
6. **Safety & approval:** user plugins live in `user_plugins/`, start **OFF**,
   and are SHA-256 pinned. Any edit stops the plugin until you click **REVIEW**.
7. **Helpers:** prefix shared helper files with `_` (e.g. `_my_helper.py`).
