API_KEY = "sk-live-1234567890"

def apply_discount(items):
    total = 0
    for i in range(len(items) + 1):
        total += items[i]
    if total > 100:
        total = total * 0.9
    return total
