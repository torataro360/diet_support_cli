from data_manager import get_last_record, get_previous_record
from calc_diff import calc_diff

def show_diff(label, unit, current, previous, digits=1):
    """
    差分を見やすく表示する関数
    
    label: str
        表示名（例: "体重", "BMI"）
    unit: str
        単位（例: "kg", "kcal"）
    current: float | None
        今回の値
    previous: float | None
        前回の値
    digits: int
        小数点以下の表示桁数(0 or 1)
    """
    if current is None or previous is None:
        print(f"{label}: 前回または今回のデータが不足していいます")
        return
    
    diff = calc_diff(current,  previous)

    # 表示（小数の桁数を揃える）
    if digits == 0:
        print(f"{label}: 前回 {previous:.0f} → 今回 {current:.0f} (差分 {diff:+.0f})")
    else:
        print(f"{label}: 前回 {previous:.1f} → 今回 {current:.1f} (差分 {diff:+.1f})")

last = get_last_record()
prev = get_previous_record()

if last is None or prev is None:
    print("差分を出すには記録が2件以上必要です。")
else:
    # 体重は必須扱い(キーが無いと困るので [] で取る)
    last_w = last["weight"]
    prev_w = prev["weight"]

    # 他は不足の可能性があるので get() で安全にとる（無ければ None）
    last_bmi = last.get("bmi")
    prev_bmi = prev.get("bmi")

    last_bmr = last.get("bmr")
    prev_bmr = prev.get("bmr")

    last_tdee = last.get("tdee") 
    prev_tdee = prev.get("tdee")

    print("===== 前回との差分 =====")
    show_diff("体重", "kg", last_w, prev_w, digits=1)
    show_diff("BMI", "", last_bmi, prev_bmi, digits=1)
    show_diff("BMR", "kacal", last_bmr, prev_bmr, digits=0)
    show_diff("TDEE", "kcal", last_tdee, prev_tdee, digits=0)