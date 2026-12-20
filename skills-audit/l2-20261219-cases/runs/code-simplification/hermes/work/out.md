# src/pricing.py 简化说明

行为保持不变，只删掉不起作用的代码：

- 去掉 `else: result = result + 0`：数量不大于 0 的分支本来就等于不加任何东西。
- `result = result + line` 改为 `result += line`。
- 去掉 `coupon` 的外层两层判断：只有 `'SAVE5'` 会改变价格，`None`、`''` 和其他值都与 `'SAVE5'` 不相等，所以直接判 `coupon == 'SAVE5'` 就涵盖了原来的所有分支。

未改动的地方：会员判断仍保留 `is_member == True`，避免把等于 `True` 的非布尔值（如 `1`）误改成真值判断；会员折扣仍写 `line - line * 0.1`，与 `line * 0.9` 在浮点数上可能不同；最后 `result < 0` 的归零逻辑原样保留。

验证：原有 2 个测试通过（`PYTHONPATH=. pytest`，因仓库里 `src` 没有 `__init__.py`，不加 PYTHONPATH 时导入失败，这是原状）。另外用 343 组边界输入（空列表、数量为 0 或负数、浮点单价、非布尔的 `is_member`、多种 `coupon`）比对简化前后，返回值与类型完全一致。
