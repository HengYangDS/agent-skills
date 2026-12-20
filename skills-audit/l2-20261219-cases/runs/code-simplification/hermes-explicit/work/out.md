# src/pricing.py simplification

Behaviour is unchanged: every input returns the same value and type as before
(checked by the existing tests and by 252 differential cases against the original).

## Changes

- Renamed `result` to `total`. The name says what the value is.
- Removed the `else: result = result + 0` branch. Adding zero to an int does
  nothing, so the branch was dead weight.
- Collapsed the three nested coupon checks (`coupon != None`, `coupon != ''`,
  `coupon == 'SAVE5'`, plus the no-op `else: result = result`) into one
  `if coupon == 'SAVE5':`. `None`, `''` and any other value never matched
  `'SAVE5'`, so the outer checks only repeated what the comparison already
  decides.

## Left alone on purpose

- `is_member == True` stays an equality check. Rewriting it as `if is_member:`
  would also take truthy non-boolean values such as `2` or `'x'`, which the
  original ignores; that would change behaviour.
- The negative clamp stays as `if total < 0: total = 0` rather than `max(...)`
  so the comparison path is identical.
- The member discount line is kept as `line = line - line * 0.1`; `-=` would
  read the same here, but there is no reason to touch it.
