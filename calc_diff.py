def calc_diff(current_record, previous_record):
    """
    今回の記録と前回の記録（どちらもdict）を受け取り、
    体重・BMI・BMR・TDEEなどの「数値項目」について
    差分（今回‐前回）を計算してdictで返す

    Parameters
    ----------
    current_record : dict
        今回の測定結果（例：{"weight": 70.2, "bmi":22.1, ...})
    previous_record : dict
        前回の測定結果

    Returns
    ----------
    diff : dict
        差分だけをまとめた辞書
        例: {"weight": +0.3, "bmi": -0.1}
    """

    # 差分を計算したいキーをここで固定する
    # 日時などは含めない
    diff_keys = ["weight", "bmi", "bmr", "tdee"]

    diff = {}

    for key in diff_keys:
        # 今回と前回の値を取り出す（キーが無い場合は None）
        current_value = current_record.get(key)
        previous_value = previous_record.get(key)

        # どちらかが数値でない場合はスキップ
        #　（初回データや古い形式の出たが混ざっても落ちないため）
        if not isinstance(current_value, (int, float)):
            continue
        if not isinstance(previous_value, (int, float)):
            continue

        # 差分を計算して保存
        diff[key] = current_value - previous_value

    return diff