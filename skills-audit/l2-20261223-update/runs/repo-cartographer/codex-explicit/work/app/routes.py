from app.services import checkout

def post_checkout(request):
    return checkout(request.json['cart_id'], request.json['user_id'])
