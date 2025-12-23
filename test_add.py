from data_manager import add_record, load_records

# 1件分のダミーデータ
new_record = {
    "date": "2025-12-12",
    "weight": 72.0,
    "bmi": 23.8,
    "bmr": 1520,
    "tdee": 2250
}

# 記録を1件追加
add_record(new_record)

# 追加後の records を確認
records = load_records()
print("現在の記録件数:", len(records))
print("最後の記録:", records[-1])
