# Why the second call printed `[2, 4]`

I ran `python3 -m pdb script.py` and set a breakpoint on the original line 2, just before `target.append(item)`. At each stop, I inspected the arguments with `a`, checked `p id(target)`, then stepped over the append with `n` and ran `p target`.

| Call | `target` before append | `id(target)` in this run | `target` after append |
| --- | --- | --- | --- |
| `add_item([1], 2)` | `[]` | `4303288768` | `[2]` |
| `add_item([3], 4)` | `[2]` | `4303288768` | `[2, 4]` |

At both stops, `p target is add_item.__defaults__[0]` returned `True`. Python evaluated `target=[]` once when it defined the function. Both calls omitted `target`, so the second call appended `4` to the same list that already held `2`. The lists `[1]` and `[3]` were passed as `items`, which the function does not use.

## Fix

I changed the default to `target=None` and create a fresh list inside the function when `target is None`. The two calls now print `[2]` and `[4]`. If the caller supplies a list, even an empty one, the function still appends to that list and returns it.
