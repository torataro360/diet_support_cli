import unicodedata
import data_manager # records.jsonの読み書きを担当（保存・取得の係）
import calc_diff # 「今回」と「前回」の差分を計算する係（計算だけ）
from datetime import datetime
from profile_manager import load_profile, save_profile

# 整数を安全に入力させるための関数
def input_int(prompt):
    while True:
        s = input(prompt).strip()
        try:
            value = int(s)
            return value
        except ValueError:
            print("\n【エラー】整数を入力してください\n")
            continue

# 小数値を安全に入力させるための関数
def input_float(prompt):
    while True:
        s = input(prompt).strip()
        try:
            value = float(s)
            return value
        except ValueError:
            print("\n【エラー】数値を入力してください\n")
            continue

# wait関数（enterキーを押すまで待機する）
def wait_enter(message="\n"):
    input(message)

# 基礎代謝（BMR）をもとめる計算式（ミフリン・セントジョー式）
def calculate_bmr(sex, weight, height, age):
    if sex == "m":
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161

# BMIをもとめる計算式
def calculate_bmi(weight, height):
    height_m = height /100
    return weight / (height_m ** 2)

# BMIによる肥満度判定をする
def fat_level(bmi):
    if bmi < 18.5:
        return "低体重"
    elif bmi < 25:
        return "適正体重"
    elif bmi < 30:
        return "1度肥満"
    elif bmi < 35:
        return "2度肥満"
    elif bmi < 40:
        return "3度肥満"
    else:
        return "4度肥満"
    
# 標準体重（BMI18.5~24.9）および適正体重範囲を返す
def standard_weight(height):
    height_m = height / 100
    std_weight = height_m ** 2 * 22
    min_weight = height_m ** 2 * 18.5
    max_weight = height_m ** 2 * 24.9
    return std_weight, min_weight, max_weight
        
# 標準体重までの減量プランを計算する関数
def weight_control(diff_kg, weight):
    """
    戻り値:
     - loss_kg_month: 1か月の安全減量上限（kg）
     - months: 目安の期間（月）
     - days: 目安の期間（日）
     - daily_deficit: 1日あたりのカロリー赤字（kcal）
    """
    if diff_kg <= 0:
        return None, None, None, 0
    
    # 1か月の最大減量kg(3％)
    loss_kg_month = weight * 0.03
    # 標準体重まで何か月かかるか
    months = diff_kg / loss_kg_month
    # 標準体重まで何日かかるか
    days = months * 30 
    # 標準体重までに減らすべきカロリー量の目安 
    total_kcal_lose = diff_kg * 7200
    # 1日あたり減らすべきカロリー量の目安
    daily_deficit = total_kcal_lose /days
    return loss_kg_month, months, days, daily_deficit


# プロフィール入力の共通関数
def prompt_profile():
    """
    プロフィール（sex, age, height）をユーザー入力で作成して返す。
    初回セットアップでも、プロフィール変更でも共通で使う。
    """
    # sex入力
    while True:
        print("性別を入力してください")
        sex = unicodedata.normalize("NFKC", input("男性 = 『m』、女性 = 『f』 :")).strip().lower()
        if sex in ("m", "f"):
            break
        print("\n【エラー】『m』または『f』で入力してください\n")

    # age入力
    while True:
        age = input_int("年齢を入力してください : ")
        if 10 <= age <= 120:
            break
        print("\n【エラー】年齢は10～120の範囲で入力してください\n")

    # height入力
    while True:
        height = input_float("身長(cm)を入力してください")
        if 100 <= height <= 230:
            break
        print("\n【エラー】身長は100~230の範囲で入力してください\n")

    # profile.json に保存する形
    return {"sex": sex, "age": age, "height": height}


# プロフィール確認/変更
def edit_profile(profile):
    """
    現在のプロフィールを表示し、希望があれば再入力して保存する。
    保存後は、呼び出し元でも新しい profile を使えるように「返す」。
    """
    print("\n===== プロフィール確認 =====")
    print(f"sex    : {profile.get('sex')}")
    print(f"age    : {profile.get('age')}")
    print(f"height : {profile.get('height')}cm")

    ans = unicodedata.normalize("NFKC", input("\n変更しますか？ (y/n): ")).strip().lower()
    if ans != "y":
        print("変更しませんでした。")
        return profile # 変更なし
    
    # 変更する場合は、共通関数で再入力
    new_profile = prompt_profile()

    # 保存（profile_amanager の関数を利用）
    save_profile(new_profile)

    print("プロフィールを保存しました。")
    return new_profile


# トップメニューの統合
def results_menu(profile, results, diff):
    """
    計算結果の表示・プロフィール変更などの操作をまとめたトップメニュー。
    results: 計算結果をまとめた辞書
    diff   : calc_diff が返す辞書（初回は None）
    """
    while True:
        print("\n===== メニュー =====")
        print("1: 基本結果")
        print("2: 詳細結果")
        print("P: プロフィール確認/変更")
        print("0: 終了")

        choice =unicodedata.normalize("NFKC", input("選択")).strip().lower()

        if choice == "1":
            # 基本結果
            show_basic(
                results["bmr"], results["tdee"], results["bmi"],
                results["fat"], results["std_weight"],
                results["min_weight"], results["max_weight"]                                         
            )

        elif choice == 2:
            # 詳細結果
            show_detail(
                results["bmr"], results["tdee"], results["bmi"], results["fat"],
                results["std_weight"], results["min_weight"], results["max_weight"],
                results["diff_kg"], results["loss_kf_month"], results["month"],
                results["days"], results["daily_deficit"],
                diff=diff
            )
            wait_enter("\nEnterを押すとメニューに戻ります")

        elif choice == "P":
            # プロフィール変更：保存しただけでなく「今の実行中」も新しい値に更新する。
            profile =edit_profile(profile)

        elif choice == "0":
            # 呼び出し元に戻る
            return profile
        
        else:
            print("\n【エラー】1 / 2 / P / 0 で選択してください\n")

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

# 基礎代謝、総消費エネルギー、BMI計算アプリ
def main():
    print("\n===== 健康管理ダイエット支援アプリ =====")
    print("""
性別・年齢・身長・体重・活動レベルを入力すると
基礎代謝量(BMR)、総消費エネルギー量(TDEE)、BMIなどを計算します
          """)
    
    # profile を読み込む（無ければ None）
    profile = load_profile()

    # profile があれば sex/age/height を入力スキップ
    if profile is not None:
        sex = profile.get("sex")
        age = profile.get("age")
        height = profile.get("height")
    
        # 最低限の妥当性チェック
        if sex in ("m", "f") and isinstance(age, int) and isinstance(height, (int, float)):
            print(f"プロフィール読込： sex={sex}, age={age}, height={height}")
        else:
            print("【警告】profile.json の中身が不正なので、再入力します。")
            profile = None

    # profile が無いなら、従来通り入力して保存
    if profile is None:
        profile = prompt_profile()
        save_profile(profile)

    # 以降は profile から取り出して使う
    sex = profile["sex"]
    age = profile["age"]
    height = profile["height"]

    while True:
        weight = input_float("体重(kg)を入力してください : ")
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
        level = input_int("活動レベル番号を1～5で入力してください :" )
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

    # 「前回の記録」を取得しておく
    # ※先に保存してしまうと「前回」がずれる可能性があるため、保存前に取る
    previous_record = data_manager.get_last_record()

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
    data_manager.add_record(current_record)

    # 「前回がある場合だけ」差分を計算する
    # 初回（記録が１件以下）では  pevious_record が　None なので差分計算しない
    diff = None
    if previous_record is not None:
        diff = calc_diff.calc_diff(current_record, previous_record)

    while True:
        print("\n===== メニュー =====")
        print("1 : 基本結果を表示する")
        print("2 : 詳細結果を表示する")
        print("P : プロフィール確認/変更")
        print("0 : 終了")

        choice = unicodedata.normalize("NFKC", input("選択してください（1/2/P/0）: ")).strip().lower()

        if choice == "1":
            show_basic(bmr, tdee, bmi, fat, std_weight, min_weight, max_weight)
        
        elif choice == "2":
            show_detail(
                bmr, tdee, bmi, fat, 
                std_weight, min_weight, max_weight, diff_kg, 
                loss_kg_month, months, days, daily_deficit,
                diff
            )

        elif choice == "p":
            # プロフィールを変更して保存し、メモリの上のprofileも更新する
            profile = edit_profile(profile)
            sex = profile["sex"]
            age = profile["age"]
            height = profile["height"]
            print(f"\nプロフィール更新： sex={sex}, age={age}, height={height}")
            # ここでは再計算しない（次の入力から繁栄でOK）。再計算したいなら次ステップで。

        elif choice == "0":
            input("\nアプリを終了します。Enter を押してください")
            break

        else:
            print("\n【エラー】1 / 2 / P/ 0 で選択してください\n")

if __name__ == "__main__":
    main()