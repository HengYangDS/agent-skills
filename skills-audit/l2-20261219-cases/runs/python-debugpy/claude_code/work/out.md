# Debugging the second call printing [2, 4]

## What the debugger showed

Ran `python3 -m pdb script.py` with a breakpoint at line 2 (`target.append(item)`) and printed `target`, `add_item.__defaults__` and `id(target)` on each call:

- First call: `target` is `[]`, `add_item.__defaults__` is `([],)`, `id(target)` is `4387574208`.
- Second call: `target` is `[2]` before appending, `id(target)` is still `4387574208`, then becomes `[2, 4]`.

Both calls received the same list object. The default `target=[]` is evaluated once when `def` runs and stored in the function's `__defaults__`; every call that omits `target` gets that same list, so the first call's `append(2)` is still there for the second call, which appends 4 to it.

## Fix

Changed the default to `None` and create a new list inside the function when `target is None`:

```python
def add_item(items, item, target=None):
    if target is None:
        target = []
    target.append(item)
    return target
```

Running the script now prints `[2]` on the first call and `[4]` on the second.
