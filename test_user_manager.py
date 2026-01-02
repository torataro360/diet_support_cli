"""
user_manager の挙動を確認するための手動テスト用スクリプト。

目的：
- users.json がどう変化するかを確認する
- active_user_id の役割を体感する
"""

from pprint import pprint

from user_manager import (
    load_users_data,
    add_user,
    set_active_user,
    get_active_user,
)


def print_state(title: str) -> None:
    """現在の users.json の状態を見やすく表示する"""
    print(f"\n=== {title} ===")
    data = load_users_data()
    pprint(data)


def main() -> None:

    # --- 初期状態 ---
    print_state("初期状態（まだ何もしていない）")

    # --- ユーザーを1人追加 ---
    user1 = add_user(
        {
            "name": "Alice",
            "sex": "f",
            "age": 30,
            "height": 160,
        }
    )
    print("\n追加したユーザー:", user1)
    print_state("1人目追加後")

    # --- ユーザーをもう1人追加 ---
    user2 = add_user(
        {
            "name": "Bob",
            "sex": "m",
            "age": 40,
            "height": 170,
        }
    )
    print("\n追加したユーザー:", user2)
    print_state("2人目追加後（active_user_id は変わらない）")

    # --- 現在のアクティブユーザー ---
    active = get_active_user()
    print("\n現在のアクティブユーザー:")
    pprint(active)

    # --- アクティブユーザーを切り替える ---
    print("\nアクティブユーザーを Bob に切り替える")
    set_active_user(user2["user_id"])
    print_state("アクティブ切り替え後")

    # --- 再度アクティブユーザーを確認 ---
    active = get_active_user()
    print("\n切り替え後のアクティブユーザー:")
    pprint(active)


if __name__ == "__main__":
        main()
