# load_records()

import json
from pathlib import Path

FILE_PATH = Path(__file__).resolve().parent / "records.json"

def load_records():
    """
    記録ファイルを読み込み、 list を返す
    ファイルがなければ空の list を返す
    """
    # ファイルが存在しないとき → 初回起動とみなし、空のリストを返す
    if not FILE_PATH.exists():
        return []

    # ファイルが存在するとき → JSON を読み込んで Python のデータとして返す
    with FILE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_records(records):
    """
    records(list)を JSON に保存する
    ファイルがない場合は新規作成し、ある場合は上書きする
    """
    with FILE_PATH.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=4)


def add_record(new_records):
    """1件分の new_record(dict) を読み込んだ records に追加して保存する。"""
    # 1. 既存の記録一覧を読み込む（なければ[]が返る）
    records = load_records()

    # 2. 新しい記録を追加
    records.append(new_records)

    # 3. まとめて保存
    save_records(records)


def get_last_record():
    """
    最後の1件(dict)を返す。記録がなければ None を返す。
    """
    records = load_records()

    if len(records) == 0:
        return None
    
    return records[-1]

def get_previous_record():
    """
    最後から２番目の記録（dict）を返す。２件未満なら None を返す。
    """
    records = load_records()

    if len(records) < 2:
        return None
    
    return records[-2]
