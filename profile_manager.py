# profile_manager.py
import json
from pathlib import Path

PROFILE_PATH = Path(__file__).resolve().parent / "profile.json"


def load_profile():
    """profile.jsonを読み込む。無ければ None。"""
    if not PROFILE_PATH.exists():
        return None
    
    try:
        with PROFILE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        # 壊れている（手編集など）場合はいったん None 扱いにする（最小実装）
        return None
    

def save_profile(profile: dict):
    """profile.json に保存する。"""
    with PROFILE_PATH.open("w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)