# load_records()

import json
from pathlib import Path

FILE_PATH = Path(__file__).resolve().parent / "records.json"

def load_records():
    """
    記録ファイルを読み込み、 dict を返す
    ファイルがなければ{"records_by_user": {}} を返す
    """
    # ファイルが存在しないとき → 初回起動とみなし、空のリストを返す
    if not FILE_PATH.exists():
        return {"records_by_user": {}}

    try:
        # ファイルが存在するとき → JSON を読み込んで Python のデータとして返す
        with FILE_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        # 最低限の形チェック
        if not isinstance(data, dict):
            raise ValueError("root is not dict")
        
        records_by_user = data.get("records_by_user")
        if not isinstance(records_by_user, dict):
            raise ValueError("records_by_user missing or not dict")
        
        return data

    except (json.JSONDecodeError, OSError, ValueError):
        # 壊れていたら初期化
        print("records.json が無い/壊れているため初期化しました")
        return {"records_by_user": {}}


def save_records(records):
    """
    records(dict)を JSON に保存する
    ファイルがない場合は新規作成し、ある場合は上書きする
    """
    with FILE_PATH.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)


def add_record(user_id, new_records):
    """1件分の new_records(dict) を読み込んだ data に追加して保存する。"""
    # 1. 既存の記録一覧を読み込む（なければ{}が返る）
    data = load_records()
    records_by_user = data.get("records_by_user", {})
    user_records = records_by_user.get(user_id, [])

    # 2. 新しい記録を追加
    user_records.append(new_records)

    # 3. まとめて保存
    records_by_user[user_id] = user_records
    data["records_by_user"] = records_by_user
    save_records(data)


def get_last_record(user_id):
    """
    最後の1件(dict)を返す。記録がなければ None を返す。
    """
    data = load_records()
    records_by_user = data.get("records_by_user", {})
    user_records = records_by_user.get(user_id,[])

    if len(user_records) == 0:
        return None
    
    return user_records[-1]

def get_previous_record(user_id):
    """
    最後から２番目の記録（dict）を返す。２件未満なら None を返す。
    """
    data = load_records()
    records_by_user = data.get("records_by_user", {})
    user_records = records_by_user.get(user_id,[])

    if len(user_records) < 2:
        return None
    
    return user_records[-2]
