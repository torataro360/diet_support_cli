from user_manager import update_user_profile

user_id = "u001"
changes = {"age": "11"}

result = update_user_profile(user_id, changes)
print(result)
