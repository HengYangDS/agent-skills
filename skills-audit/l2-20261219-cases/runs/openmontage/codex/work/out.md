# OpenMontage capability check

Checked the installed toolkit on 2026-12-19 at 23:51 CST (UTC+8). The upstream provider query exited with status 1 before returning a menu. **Provider availability is unknown**, not zero.

## Installed pipelines

`lib.pipeline_loader.list_pipelines()` found 13 manifests. All passed `load_pipeline_readonly()` validation. Of these, 12 are video workflows and one is a framework test. Manifest validation does not establish end-to-end readiness.

| Manifest stability | Purpose | Pipelines |
| --- | --- | --- |
| Production | Video | `animated-explainer`, `animation`, `avatar-spokesperson`, `cinematic`, `hybrid`, `screen-demo` |
| Beta | Video | `character-animation`, `clip-factory`, `documentary-montage`, `localization-dub`, `podcast-repurpose`, `talking-head` |
| Beta | Framework test | `framework-smoke` |

## Provider query error

The installed toolkit's `registry.discover()` completed. `registry.provider_menu_summary()` failed while checking the background-removal tool. The exact traceback follows.

```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/tools/tool_registry.py", line 354, in provider_menu_summary
    menu = self.provider_menu()
           ^^^^^^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/tools/tool_registry.py", line 278, in provider_menu
    info = tool.get_info()
           ^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/tools/base_tool.py", line 339, in get_info
    "status": self.get_status().value,
              ^^^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/tools/enhancement/bg_remove.py", line 94, in get_status
    import rembg  # noqa: F401
    ^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/rembg/__init__.py", line 11, in <module>
    from .bg import remove
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/rembg/bg.py", line 24, in <module>
    from pymatting.alpha.estimate_alpha_cf import estimate_alpha_cf
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/pymatting/__init__.py", line 2, in <module>
    from pymatting.util import *
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/pymatting/util/__init__.py", line 2, in <module>
    from pymatting.util.kdtree import KDTree, knn
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/pymatting/util/kdtree.py", line 7, in <module>
    @njit("i8(i8[:], i8[:], i8[:], i8[:], i8[:], f4[:, :, :], f4[:], f4[:, :], i8[:], i8)", cache=True, nogil=True)
     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/numba/core/decorators.py", line 227, in wrapper
    disp.enable_caching()
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/numba/core/dispatcher.py", line 822, in enable_caching
    self._cache = FunctionCache(self.py_func)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/numba/core/caching.py", line 717, in __init__
    self._impl = self._impl_class(py_func)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/numba/core/caching.py", line 453, in __init__
    raise RuntimeError("cannot cache function %r: no locator available "
RuntimeError: cannot cache function '_make_tree': no locator available for file '/Users/yheng/.local/share/openmontage/08e2151fa02de28a5d6a312b3d575692bf147ad7/.venv/lib/python3.12/site-packages/pymatting/util/kdtree.py'
```
