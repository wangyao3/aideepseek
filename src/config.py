import os
import json

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "retention_days": 3,
    "auto_start": False,
    "start_minimized": True,
    "float_enabled": True,
    "float_auto_hide_ms": 3000,
    "float_pos_x": None,
    "float_pos_y": None,
}


def _ensure_dir():
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_config():
    """加载配置"""
    _ensure_dir()
    if not os.path.exists(CONFIG_PATH):
        return dict(DEFAULT_CONFIG)

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            config = json.load(f)
        # 补全缺失字段
        for key, value in DEFAULT_CONFIG.items():
            config.setdefault(key, value)
        return config
    except Exception:
        return dict(DEFAULT_CONFIG)


def save_config(config):
    """保存配置"""
    _ensure_dir()
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_retention_days():
    """获取保存期限（天）"""
    return load_config().get("retention_days", 3)


def set_auto_start(enabled):
    """设置开机自启（写注册表）"""
    import winreg
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "ClipboardHistory"

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE
        )
        if enabled:
            exe_path = os.path.abspath(sys.argv[0])
            if exe_path.endswith(".py"):
                exe_path = f'"{os.path.join(os.path.dirname(exe_path), ".venv", "Scripts", "pythonw.exe")}" "{exe_path}"'
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass


import sys
