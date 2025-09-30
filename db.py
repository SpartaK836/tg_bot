import s_taper
from s_taper.consts import *


shema = {
    'user_ID': INT+KEY,
    'name': TEXT,
    'age': INT,
    'city': TEXT
}
users_db = s_taper.Taper('users', 'data.db').create_table(shema)


def write_user(user_list: list):
    user = read_user(user_list[0])
    if not user:
        users_db.write(user_list)
        return True
    else:
        return False

def read_user(user_id: int):
    user = users_db.read('user_ID', user_id)
    return user
