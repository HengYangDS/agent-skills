def compute_price(items, is_member, coupon):
    result = 0
    for item in items:
        if item['qty'] > 0:
            line = item['qty'] * item['unit']
            if is_member == True:
                line = line - line * 0.1
            result += line
    if coupon == 'SAVE5':
        result -= 5
    if result < 0:
        result = 0
    return result
