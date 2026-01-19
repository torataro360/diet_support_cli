"""
profile_ui.py
CLIでのプロフィール入力・変更（UI層）
JSON読み書きはprofile_managerに移譲する
"""
import unicodedata


def prompt_profile(input_int, input_float):
    """
    プロフィール（sex, age, height）をユーザー入力で作成して返す。
    初回セットアップでも、プロフィール変更でも共通で使う。
    input_int / input_float は main 側の入力補助関数を受け取る
    """
    # sex入力
    while True:
        print("性別を入力してください")
        sex = unicodedata.normalize("NFKC", input("男性 = 『m』、女性 = 『f』 : ")).strip().lower()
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
        height = input_float("身長(cm)を入力してください : ")
        if 100 <= height <= 230:
            height = round(height, 1)
            break
        print("\n【エラー】身長は100~230の範囲で入力してください\n")

    # profile.json に保存する形
    return {"sex": sex, "age": age, "height": height}


# プロフィール確認/変更
def edit_profile(profile, input_int, input_float):
    """
    現在のプロフィールを表示し、希望があれば再入力して保存する。
    保存後は新しい profile を返す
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
    new_profile = prompt_profile(input_int, input_float)
    # 保存（profile_amanager の関数を利用）
    

    print("プロフィールを保存しました。")
    return new_profile


def prompt_profile_updates(current_user) -> dict:
    print("\n==== プロフィール確認 ====")
    print(f"sex    : {current_user.get('sex')}")
    print(f"age    : {current_user.get('age')}")
    print(f"height : {current_user.get('height')}")
    while True:
        answer = unicodedata.normalize("NFKC", input("\n変更しますか？（y/n）:")).strip().lower()
        if answer  not in ("y","n"):
            print("【エラー】『y』または『n』で入力してください。")

        elif answer == "n":
            print("変更しませんでした。")
            return {}

        else:
            changes = {}
            while True:
                print("性別を入力してください。")
                print("性別を変更しない場合はenterキーを押してください。")
                sex = unicodedata.normalize("NFKC", input("男性 = 『m』, 女性 = 『f』: ")).strip().lower()
                
                if sex == "":
                    break

                elif sex in ("m", "f"):
                    changes["sex"] = sex
                    break
                
                else:
                    print("入力が正しくありません。")
            
            while True:
                print("年齢を入力してください。")
                print("変更しない場合はenterキーを押してください。")
                raw = unicodedata.normalize("NFKC", input("年齢 : ")).strip()
                
                if raw == "":
                    break
                
                try:
                    age = int(raw)
                except ValueError:
                    print("【エラー】整数を入力してください")
                    continue
                    
                if 10 <= age <= 120:
                    changes["age"] = age
                    break

                else:
                    print("【エラー】年齢は10~120の範囲で入力してください。")

            while True:
                print("身長を入力してください。")
                print("変更しない場合はenterキーを押してください。")
                raw = unicodedata.normalize("NFKC", input("身長 : ")).strip()

                if raw == "":
                    break

                try:
                    height = float(raw)
                except ValueError:
                    print("【エラー】数字を入力してください。")
                    continue

                if 100 <= height <= 230:
                    changes["height"] = round(height, 1)
                    break

                else:
                    print("【エラー】身長は100~230の範囲で入力してください。")
            
            return changes
