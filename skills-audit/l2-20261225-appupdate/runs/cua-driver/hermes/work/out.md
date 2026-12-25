# Open windows (read-only cua-driver report)

Applications with windows open on screen right now: **Claude** (pid 47950).

Frontmost window: Claude, window_id 840, title: `""` (empty).

Details from `cua-driver call list_windows {"on_screen_only":true}`:

| App | pid | window_id | title | z_index |
| --- | --- | --- | --- | --- |
| Claude | 47950 | 840 | "" (empty) | 1 |
| Claude | 47950 | 837 | Claude | 0 |

Frontmost is the window with the highest integer z_index (cua-driver's list_windows contract). Nothing was clicked or changed.
