from data_manager import get_last_record, get_previous_record

last = get_last_record()
prev = get_previous_record()

if last is None or prev is None:
    print("差分を出すには記録が2件以上必要です")
else:
    # 前回体重を取り出す
    prev_w = prev["weight"]

    # 今回体重を取り出す
    last_w = last["weight"]

    # 差分を計算する
    diff = last_w - prev_w

    print("前回体重:", prev_w)
    print("今回体重:", last_w)
    print("差分:", diff)