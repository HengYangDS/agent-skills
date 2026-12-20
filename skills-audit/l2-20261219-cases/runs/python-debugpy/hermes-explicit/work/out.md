# 第二次调用为什么打印 [2, 4]

## 调试器看到的现象

用 `python3 -m pdb script.py` 在 `add_item` 第 2 行 `target.append(item)` 下断点，两次调用各停一次：

| 调用 | `p target` | `p id(target)` |
| --- | --- | --- |
| 第一次 `add_item([1], 2)` | `[]` | `4415610432` |
| 第二次 `add_item([3], 4)` | `[2]` | `4415610432` |

第二次停下时 `p add_item.__defaults__` 输出 `([2],)`。两次的 `id(target)` 相同，说明 `target` 指向的是同一个列表对象，也就是函数定义时求值一次、存在 `__defaults__` 里的那个默认参数。

## 原因

`def add_item(items, item, target=[])` 的默认值 `[]` 只在 `def` 执行时创建一次。每次调用不传 `target`，都会拿到这个同一个列表；第一次 `append(2)` 之后它变成 `[2]`，第二次再 `append(4)` 就成了 `[2, 4]`。

## 修复

`script.py` 改为默认 `target=None`，在函数内新建列表：

```python
def add_item(items, item, target=None):
    if target is None:
        target = []
    target.append(item)
    return target
```

## 验证

`python3 script.py` 输出：

```
[2]
[4]
```

另外 `add_item([1], 2, [9])` 返回 `[9, 2]`，显式传入的 `target` 行为不变。
