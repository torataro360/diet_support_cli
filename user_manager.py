# user_manager.py
"""
users.json を管理するモジュール（IO + ユーザー操作）
目時:
- 複数ユーザーを保存する
- 一覧表示できる
- アクティブユーザー(active_user_id)を切り替えられる
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

USERS_PATH = Path(__file__).resolve().parent / "users.json"


# -------------------------
# 低レベル: 読み書き（IO）
# -------------------------

def load_users_data() -> Dict[str, Any]:
    """
    users.json を読み込み、辞書で返す。
    ファイルが無い/壊れている場合は、初期データを返す。
    """
    if not USERS_PATH.exists():
        return {"active_user_id": None, "users": []}
    
    try:
        with open(USERS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            # 最低限の形チェック
            if not isinstance(data,dict):
                raise ValueError("root is not dict")
            if "users" not in data or not isinstance(data["users"], list):
                raise ValueError("users missing or not list")
            if "active_user_id" not in data:
                data["active_user_id"] = None

            active_id = data.get("active_user_id")
            if isinstance(active_id, str):
                if find_user(data["users"], active_id) is None:
                    data["active_user_id"] = None

            return data
    except (json.JSONDecodeError, OSError, ValueError):
        # 壊れていたら初期化（現段階では「壊れたら作り直す」でOK）
        print("users.json が無い/壊れているため初期化しました")
        return {"active_user_id": None, "users": []}
    

def save_users_data(data: Dict[str, Any]) -> None:
    """users.json に保存する。"""
    with open(USERS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# -------------------------
# 中レベル: 検索/生成
# -------------------------

def generate_next_user_id(users: List[Dict[str, Any]]) -> str:
    """
    次の user_id を生成する（u001, u002, ...)
    """
    # 既存のIDから最大番号を探す
    max_n = 0
    for u in users:
        uid = u.get("user_id", "")
        if isinstance(uid, str) and uid.startswith("u") and uid[1:].isdigit():
            # isinstance(uid, str) uid が文字列であることを確認
            # uid.startswith("u") 先頭が"u"で始まっているかを確認 "u005"はOK　"x005"はNG
            # uid[1:] 2文字め以降を意味する "u005"[1:] → "005"
            # .isdigit()　全て数字かを判定
            # uid[1:].isdigit() 2文字目以降がすべて数字かを判断　"005".isdigit() はOK "05a".isdigit()はNG
            n = int(uid[1:])
            # "u005" の "005" 部分を整数に変換する
            # n は番号として比較できる状態になる
            if n > max_n:
                # 今回のユーザー番号 n がこれまでの最大 max_n より大きければ更新
                # ループが最後まで回ると max_n には、形式が正しい user_id の中で最大の番号が入る 
                max_n = n
    return f"u{max_n + 1:03d}"
        # 次のIDを作って返す
        # :03d 整数を3桁のゼロ埋めで文字列化するフォーマット指定
        # 6 → "006" 12 → "012" 123 → "123"



def find_user(users: List[Dict[str, Any]], user_id: str) -> Optional[Dict[str, Any]]:
    """users の中から user_id が一致するユーザー辞書を返す（無ければ None）"""
    for u in users:
        if u.get("user_id") == user_id:
            return u
    return None


# ------------------------
# 高レベル: 公開API（登録/一覧/選択）
# ------------------------

def add_user(profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    add_user の Docstring
    
    :param profile: profile を受け取り、新規ユーザーとして追加して保存する。
    :type profile: Dict[str, Any]
    :return: 追加したユーザー辞書を返す
    :rtype: Dict[str, Any]
    """
    data = load_users_data()
    users = data["users"]

    user_id = generate_next_user_id(users)

    new_user = {
        "user_id": user_id,
        "name": profile.get("name"),
        "sex": profile.get("sex"),
        "age": profile.get("age"),
        "height": profile.get("height"),
    }
    users.append(new_user)

    # 初回登録ならそのユーザーをアクティブにする
    if data.get("active_user_id") is None:
        data["active_user_id"] = user_id

    save_users_data(data)
    return new_user


def list_users() -> List[Dict[str, Any]]:
    """
    list_users の Docstring
    
    :return: ユーザー一覧を返す（保存データの users のみ）。
    :rtype: List[Dict[str, Any]]
    """
    data = load_users_data()
    return data["users"]


def set_active_user(user_id: str) -> bool:
    """
    set_active_users の Docstring
    
    :param user_id: active_user_id を user_id に切り替える
    :type user_id: str
    :return: 成功したら True、存在しなければ False
    :rtype: bool
    """
    data = load_users_data()
    users = data["users"]

    if find_user(users, user_id) is None:
        return False
    
    data["active_user_id"] = user_id
    save_users_data(data)
    return True


def get_active_user() -> Optional[Dict[str, Any]]:
    """現在のアクティブユーザー辞書を返す（無ければ None）"""
    data = load_users_data()
    uid = data.get("active_user_id")
    if not isinstance(uid, str):
        return None
    return find_user(data["users"], uid)


def update_user_profile(user_id: str, changes: dict) -> dict | None:
    """
    指定した user_id のユーザーについて、
    sex / age / height を部分更新して保存する
    
    成功: 更新後の user dict
    失敗: None (user_idが存在しない)
    """
    data = load_users_data()
    users = data.get("users",[])

    target_user = find_user(users, user_id)
    if target_user is None:
        return None
    
    # 許可するキーを限定
    allowed_keys = {"sex", "age", "height"}
    updated = False

    for key, value in changes.items():
        if key not in allowed_keys:
            continue

        if key == "sex":
            if value in ("m", "f"):
                if target_user.get("sex") != value:
                    target_user["sex"] = value
                    updated = True
            else:
                print("【エラー】性別は 'm' または 'f' で入力してください。")

        elif key == "age":
            try:
                age = int(value)
            except (TypeError, ValueError):
                print("【エラー】年齢は整数で入力してください。")
            else:
                if 10 <= age <= 120:
                    if target_user.get("age") != age:
                        target_user["age"] = age
                        updated = True
                else:
                    print("【エラー】年齢は10~120の範囲で入力してください。")

        elif key == "height":
            try:
                height = float(value)
            except (TypeError, ValueError):
                print("【エラー】身長は数値で入力してください。")
            else:
                height = round(height, 1)
                if 100 <= height <= 230:
                    if target_user.get("height") != height:
                        target_user["height"] = height
                        updated = True
                else:
                    print("【エラー】身長は100~230(cm)の範囲で入力してください。")
    if updated:
        save_users_data(data)
        
    return target_user