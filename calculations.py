"""
calculatios.py
計算ロジック（副作用なし）をまとめたモジュール。
main（ダイエット支援アプリ.py)から呼び出して使う。
"""

# 基礎代謝（BMR）をもとめる計算式（ミフリン・セントジョー式）
def calculate_bmr(sex, weight, height, age):
    """基礎代謝を（BMR）を求める計算式（ミフリン・セントジョー式）"""
    if sex == "m":
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161


def calculate_bmi(weight, height):
    """BMIを求める計算式"""
    height_m = height /100
    return weight / (height_m ** 2)


def fat_level(bmi):
    """BMIによる肥満度判定"""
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
    

def standard_weight(height):
    """  
    標準体重（BMI=22）と、適正体重範囲（BMI 18.5～24.9）を返す
    戻り値：（std_weight, min_weight, max_weight)
    """
    height_m = height / 100
    std_weight = height_m ** 2 * 22
    min_weight = height_m ** 2 * 18.5
    max_weight = height_m ** 2 * 24.9
    return std_weight, min_weight, max_weight
        

def weight_control(diff_kg, weight):
    """
    標準体重までの減量プランを計算する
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