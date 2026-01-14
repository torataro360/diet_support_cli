# test_update_user_profile

from profile_ui import prompt_profile_updates
from user_manager import (
    get_active_user,
    update_user_profile
)


active_user = get_active_user()
changes = prompt_profile_updates(active_user)
update_user_profile(active_user["user_id"], changes)
