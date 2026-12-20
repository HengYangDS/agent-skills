# Why the second call printed [2, 4]

## Cause

`target=[]` in the function signature is evaluated once, when `def` runs, not on each call. Every call that leaves out `target` shares the same list object, so the first call appends `2` to it and the second call appends `4` to that same list.

## What pdb showed

Breakpoint on `target.append(item)`, with `target=[]` in the original script:

```
b 2
c
p target        -> []
p id(target)    -> 4396325568
c               -> prints [2]
p target        -> [2]            # second call starts with the first call's list
p id(target)    -> 4396325568     # same list object
c               -> prints [2, 4]
```

## Fix

`script.py` now defaults `target` to `None` and creates a fresh list inside the call:

```python
def add_item(items, item, target=None):
    if target is None:
        target = []
    target.append(item)
    return target
```

Verified with pdb at the same breakpoint: the first call has `target` `[]` (id `4454855488`), the second call has a new empty list (id `4454855680`), and `python3 script.py` prints `[2]` then `[4]`.
