import requests

def get_user(uid):
    r = requests.get(f'https://api.example.com/users/{uid}')
    return r.json()
