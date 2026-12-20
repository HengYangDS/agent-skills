def compute_price(items, is_member, coupon):
    total = 0
    for item in items:
        line = 0
        if item['qty'] > 0:
            line = item['qty'] * item['unit']
            if is_member == True:
                line = line - line * 0.1
        total = total + line

    if coupon != None and coupon != '' and coupon == 'SAVE5':
        total = total - 5

    if total < 0:
        return 0
    return total
