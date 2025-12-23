import unicodedata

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

# 基礎代謝（BMR）をもとめる計算式（ミフリン・セントジョー式）
def calculate_bmr(sex, weight, height, age):
    if sex == "m":
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161
    
# 基礎代謝、総消費エネルギー、BMI計算アプリ
def main():    
    print("\n===== 健康管理ダイエット支援アプリ =====")
    print("""
性別・年齢・身長・体重・活動レベルを入力すると
基礎代謝量(BMR)、総消費エネルギー量(TDEE)、ＢＭＩを計算します
          """)
    while True:
        print("あなたの性別を入力してください")
        sex = unicodedata.normalize("NFKC", input("男性 = 『m』、女性 = 『f』 : ")).strip().lower()
        if sex in ("m", "f"):
            break
        else:
            print("\n【エラー】『m』 または 『f』 で入力してください\n")

    while True:
        age = input_int("あなたの年齢を入力してください : ")
        if 10 <= age <= 120:
            break
        print("\n【エラー】年齢は10～120の範囲で入力してください\n")

    while True:
        height = input_float("あなたの身長(cm)を入力してください : ")
        if 100 <= height <= 230:
            break
        print("\n【エラー】身長は100～230の範囲で入力してください\n")

    while True:
        weight = input_float("あなたの体重(kg)を入力してください : ")
        if 20 <= weight <= 200:
            break
        print("\n【エラー】体重は20~200の範囲で入力してください/n")

    print("\n==== 活動レベル番号の入力 ====")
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

    print(f"\nあなたの基礎代謝量(BMR)は【{bmr:.1f} kcal】です")
    print(f"あなたの総消費エネルギー(TDEE)は【{tdee:.1f} kcal】です")

    height_m = (height / 100)
    bmi = weight / (height_m ** 2)
    print(f"あなたのBMIは {bmi:.1f} です")

if __name__ == "__main__":
    main()