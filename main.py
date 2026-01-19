import unicodedata
import data_manager # records.jsonの読み書きを担当（保存・取得の係）
import calc_diff # 「今回」と「前回」の差分を計算する係（計算だけ）
from datetime import datetime
from profile_ui import prompt_profile_updates, prompt_profile
from calculations import (
    calculate_bmr,
    calculate_bmi,
    fat_level,
    standard_weight,
    weight_control
)
from user_manager import (
    get_active_user,
    add_user,
    list_users,
    set_active_user,
    update_user_profile
)

def normalize_text(s: str) -> str:
    return unicodedata.normalize("NFKC", s).strip()

# 整数を安全に入力させるための関数
def input_int(prompt: str) -> int:
    while True:
        s = normalize_text(input(prompt))
        if s == "":
            print("\n【エラー】空です。整数を入力してください。\n")
            continue
        try:
            return int(s)
        except ValueError:
            print("\n【エラー】整数を入力してください\n")


# 小数値を安全に入力させるための関数
def input_float(prompt: str) -> float:
    while True:
        s = normalize_text(input(prompt))
        if s == "":
            print("\n【エラー】空です。数値を入力してください。\n")
            continue
        try:
            return float(s)
        except ValueError:
            print("\n【エラー】数値を入力してください\n")


# wait関数（enterキーを押すまで待機する）
def wait_enter(message="\n"):
    input(message)


# サブメニュー基本（BMR, TDEE, BMI, 肥満度, 適正体重）
def show_basic(bmr, tdee, bmi, fat, std_weight, min_weight, max_weight):
    print(f"\n===== 基本結果 =====")
    print(f"基礎代謝量(BMR): {bmr:.1f} kcal")
    print(f"総消費エネルギー(TDEE): {tdee:.1f} kcal")
    print(f"BMI: {bmi:.1f}")
    print(f"肥満度: {fat}")
    print(f"標準体重: {std_weight:.1f} kg")
    print(f"適正体重範囲: {min_weight:.1f} kg ~ {max_weight:.1f} kg")
    wait_enter("\nEnterを押すとメニューに戻ります")


# サブメニュー詳細（推奨摂取カロリー、具体例）
def show_detail(bmr, tdee, bmi, fat,
                std_weight, min_weight, max_weight, diff_kg,
                loss_kg_month, months, days, daily_deficit,
                diff=None):
    print(f"\n===== 詳細結果 =====")
    print(f"【現在の状態】")
    print(f"基礎代謝量(BMR): {bmr:.1f} kcal")
    print(f"総消費エネルギー(TDEE): {tdee:.1f} kcal")
    print(f"BMI: {bmi:.1f}")
    print(f"肥満度: {fat}")
    wait_enter(message="\nEnterを押すと【標準体重】との比較を表示します")
    print("\n【標準体重との比較】")
    print(f"標準体重: {std_weight:.1f} kg")
    print(f"適正体重範囲: {min_weight:.1f} kg ~ {max_weight:.1f} kg")
    if diff_kg > 0:
        print(f"標準体重まで -{diff_kg:.1f} kg")
        wait_enter(message="\nEnterを押すと【減量プラン】を表示します")
    else:
        print("すでに標準体重以下です")
        print("減量する必要はありません")
        wait_enter(message="\nEnterを押すとメニューに戻ります")
    if diff_kg > 0:
        print("\n【減量プラン】")
        print(f"推奨される一か月の減量幅の上限: {loss_kg_month:.1f} kg")
        print(f"標準体重にまで必要な減量期間: {months:.1f} カ月(約{days:.1f}日)")
        print(f"一日あたり減らすべきカロリー: {daily_deficit:.1f} kcal")
        wait_enter("\nEnterを押すと【前回との差】を表示します")
    # ---前回との差(diff)の表示---
    # diff はcalc_diffが返す辞書を想定
    # 初回などでdiffが作れない場合はNoneのままにする
    print("\n【前回との差】")
    if not diff:
        print("初回のため差分はありません")
        wait_enter(message="\nEnterを押すとメニューに戻ります")
    else:
        # 表示したい項目を固定
        labels = {
            "weight": "体重",
            "bmi": "BMI",
            "bmr": "基礎代謝量(BMR)",
            "tdee": "総消費エネルギー(TDEE)"
        }
        for key, label in labels.items():
            value = diff.get(key)
            if isinstance(value, (int, float)):
                # +0.2のように符号付で表示（小数１桁）
                print(f"{label}: {value:+.1f}")
            else:
                print(f"{label}: ---")
        wait_enter(message="\nEnterを押すとメニューに戻ります")


def choose_or_create_user(input_int_func, input_float_func):
    """
    起動時に「今回のアクティブユーザー」を確定して返す。
    
    戻り値:
      active_user: Dict[str, Any] 形式のユーザー辞書
      例: {"user_id":"u001","name":"Alice","sex":"f","age":30,"height":160}
    """
    # 1) active_user が存在するか確認する
    active_user = get_active_user()
    if active_user is not None:
        print(f"アクティブユーザー: {active_user['user_id']}({active_user.get('name')})")
        return active_user
    
    # 2) いなければ「初回」なので新規ユーザー登録に進む
    print("ユーザーがまだ登録されていません。新規ユーザーを作成します。")
    return create_user(input_int_func, input_float_func)


def create_user(input_int_func, input_float_func) -> dict:
    """
    新たにユーザー登録を行うための関数
    """
    print("新たにユーザー登録を行います。")
     # profile_ui の入力関数を利用して「sex/age/height」を作る
    profile = prompt_profile(input_int_func, input_float_func)

    # name は今は任意（空でもOK）にする。
    name = unicodedata.normalize("NFKC", input("名前（任意。空でもOK）: ")).strip()
    if name == "":
        name = None

    # user_manager に渡す形にまとめる
    profile_for_user = {
        "name": name,
        "sex": profile["sex"],
        "age": profile["age"],
        "height": profile["height"],
    }

    new_user = add_user(profile_for_user)
    print(f"\n新規ユーザーを生成しました: {new_user['user_id']}({new_user.get('name')})")
    return new_user


# 基礎代謝、総消費エネルギー、BMI計算アプリ
def main():
    print("\n===== 健康管理ダイエット支援アプリ =====")
    print("""
性別・年齢・身長・体重・活動レベルを入力すると
基礎代謝量(BMR)、総消費エネルギー量(TDEE)、BMIなどを計算します
          """)
    
    # -------------------------
    # 起動時: ユーザー設定
    # -------------------------
    active_user = choose_or_create_user(input_int, input_float)

    # 以降の計算に使うプロフィール情報を取り出す
    sex = active_user["sex"]
    age = active_user["age"]
    height = active_user["height"]

    print(f"プロフィール: sex={sex},age={age}, height={height}")
    while True:
        print("===== メニュー =====")
        print("i : 体重・活動量を入力")
        print("p : プロフィール（性別・年齢・身長）編集")
        print("u : ユーザー切替")
        print("a : 新規ユーザー登録")
        print("0 : 終了する")

        choice = unicodedata.normalize("NFKC", input("\n選択してください（i/p/u/a/0）:")).strip().lower()
        if choice not in ("i", "p", "u", "a", "0"):
            print("【エラー】i / p / u / a / 0 で入力してください。")
            continue

        if choice == "p":
            # 現在のactive_user を編集対象にする
            changes = prompt_profile_updates(active_user)

            if not changes:
                print("変更はありません。")
                continue

            updated = update_user_profile(active_user["user_id"], changes)
            if updated is None:
                print("\n【エラー】ユーザーが見つかりませんでした。")
                continue

            # メモリ上の　active_user / sex / height も更新して整合をとる
            active_user = updated
            sex = active_user["sex"]
            age = active_user["age"]
            height = active_user["height"]

            print("プロフィールを変更しました。")
            print(f"プロフィール: sex={sex}, age={age}, height={height}")

        elif choice == "u":
            # ユーザー一覧を表示（最小）
            users = list_users()
            for u in users:
                print(f"{u.get('user_id')} : {u.get('name')}")
            
            # まずは user_id を直打ちでOK（UI改善は後）
            new_id = unicodedata.normalize("NFKC", input("切り替え先 user_id(例: u002) :")).strip()
            ok = set_active_user(new_id)
            if not ok:
                print("\n【エラー】その user_id は存在しません")
                continue

            # メモリ上の　active_user も更新する（重要）
            active_user = get_active_user()
            sex = active_user["sex"]
            age = active_user["age"]
            height = active_user["height"]
            print(f"\nユーザー切替完了: {active_user['user_id']} ({active_user.get('name')})")
            print(f"プロフィール: sex={sex}, age={age}, height={height}")

        elif choice == "a":
            new_user = create_user(input_int, input_float)
            set_active_user(new_user["user_id"])  # actibe_user_id を更新

            active_user = new_user
            sex = active_user["sex"]
            age = active_user["age"]
            height = active_user["height"]

            print(f"\nアクティブユーザー: {active_user['user_id']}({active_user.get('name')})")
            print(f"プロフィール: sex={sex}, age={age}, height={height}")
            continue

        elif choice == "0":
            print("\nアプリを終了します。enterを押してください。")
            return

        elif choice == "i":
            break

    while True:
        weight = input_float("\n体重(kg)を入力してください : ")
        if 20 <= weight <= 200:
            break
        print("\n【エラー】体重は20~200の範囲で入力してください\n")

    print("\n===== 活動レベル番号の入力 =====")
    print("1 : 0～5000歩、運動習慣なし、座位時間が長い")
    print("2 : 6000～8000歩、筋トレ有酸素1～2回/週、通勤や仕事で適度に歩く")
    print("3 : 8000～12000歩、筋トレ有酸素3～5回/週、立ち歩きでの業務が多い")
    print("4 : 12000～16000歩、筋トレ有酸素6～7回/週、体力仕事・スポーツ練習者")
    print("5 : 16000歩以上、フルタイムの肉体労働（建設、農業）、競技レベルのアスリート")

    activity_factors = {
        1: 1.2,
        2: 1.375,
        3: 1.55,
        4: 1.725,
        5: 1.9,
    }

    while True:
        level = input_int("\n活動レベル番号を1～5で入力してください :" )
        if level in activity_factors:
            break
        else:
            print("\n【エラー】1～5の数字で入力してください\n")

    activity_factor = activity_factors[level]

    bmr = calculate_bmr(sex, weight, height, age)
    tdee = bmr * activity_factor
    bmi = calculate_bmi(weight, height)
    fat = fat_level(bmi)
    std_weight, min_weight, max_weight = standard_weight(height)
    diff_kg = weight - std_weight
    loss_kg_month,months, days, daily_deficit = weight_control(diff_kg, weight)
    dt = datetime.now()
    dt_iso = dt.isoformat(timespec='minutes')
    
    # --------------------
    # 記録の保存と差分計算
    # --------------------


    # アクティブユーザーのユーザーIDを取得し「前回の記録」を取得しておく
    # ※先に保存してしまうと「前回」がずれる可能性があるため、保存前に取る
    uid = active_user["user_id"]

    previous_record = data_manager.get_last_record(uid)

    # 今回の入力・計算結果を「１件の記録(dict)」にまとめる
    # ※保存形式（キー名）は、 records.jsonの１件分の構造に合わせる
    current_record = {
        "sex": sex,
        "age": age,
        "height": height,
        "weight": round(weight, 1),
        "activity_level": level,
        "activity_factor": activity_factor,
        "bmr": round(bmr, 1),
        "tdee": round(tdee, 1),
        "bmi": round(bmi, 1),
        "fat": fat,
        "std_weight": round(std_weight, 1),
        "min_weight": round(min_weight, 1),
        "max_weight": round(max_weight, 1),
        "dt_iso": dt_iso
    }

    # 今回の記録をrecords>jsonに保存する
    data_manager.add_record(uid, current_record)

    # 「前回がある場合だけ」差分を計算する
    # 初回（記録が１件以下）では  pevious_record が　None なので差分計算しない
    diff = None
    if previous_record is not None:
        diff = calc_diff.calc_diff(current_record, previous_record)

    while True:
        print("\n===== メニュー =====")
        print("1 : 基本結果を表示する")
        print("2 : 詳細結果を表示する")
        print("0 : 終了")

        choice = unicodedata.normalize("NFKC", input("\n選択してください（1/2/0）: ")).strip().lower()

        if choice == "1":
            show_basic(bmr, tdee, bmi, fat, std_weight, min_weight, max_weight)
        
        elif choice == "2":
            show_detail(
                bmr, tdee, bmi, fat, 
                std_weight, min_weight, max_weight, diff_kg, 
                loss_kg_month, months, days, daily_deficit,
                diff
            )


        elif choice == "0":
            input("\nアプリを終了します。Enter を押してください")
            break

        else:
            print("\n【エラー】1 / 2 / 0 で選択してください\n")

if __name__ == "__main__":
    main()