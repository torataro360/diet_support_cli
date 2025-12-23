from data_manager import save_records

dummy = [
    {"date": "2025-12-10", "weight": 70.5},
    {"date": "2025-12-11", "weight": 71.0}
]

save_records(dummy)

print("保存が完了しました。 records.json を確認してください。")