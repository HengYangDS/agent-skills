def add_item(items, item, target=None):
    if target is None:
        target = []
    target.append(item)
    return target

print(add_item([1], 2))
print(add_item([3], 4))
