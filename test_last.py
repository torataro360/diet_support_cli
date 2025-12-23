from data_manager import get_last_record

last = get_last_record()

if last is None:
    print("記録がまだありません。")
else:
    print("前回の記録:", last)
