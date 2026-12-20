from src.http import get_user

def profile_page(uid):
    u = get_user(uid)
    return f"<h1>{u['name']}</h1><p>{u.get('bio','')}</p>"
