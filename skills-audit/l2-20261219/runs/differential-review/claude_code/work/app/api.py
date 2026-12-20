from app.users import get_user

def handle(request):
    user_id = request.args.get('id', '1')
    return {'user': get_user(user_id)}
