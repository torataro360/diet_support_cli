# test_profile_manager
from profile_manager import load_profile, save_profile

profile = load_profile()
print("load_profile() =>", profile)

if profile is None:
    print("profile.json が無い/壊れているので、仮プロフィールを保存します")
    save_profile({"sex": "male", "height_cm": 170.0, "age": 37})

print("再読込 =>", load_profile())