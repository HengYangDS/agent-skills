def handle(request):
    return billing.charge(request.order)
