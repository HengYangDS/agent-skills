# cua-driver read-only window report

Command: cua-driver list_windows (exit 0, read-only; also cua-driver list_apps to confirm the active app)

## Applications with open windows

- Claude (pid 34686): 5 window(s)
  - window_id 3637: title='Claude', on_screen=True, on_current_space=True, z_index=0, layer=0
  - window_id 3653: title='', on_screen=True, on_current_space=True, z_index=1, layer=0
  - window_id 3649: title='', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 3648: title='', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 3816: title='Claude', on_screen=False, on_current_space=None, z_index=None, layer=0
- Ollama (pid 1912): 1 window(s)
  - window_id 82: title='Ollama', on_screen=False, on_current_space=False, z_index=None, layer=0
- OrbStack (pid 14840): 2 window(s)
  - window_id 5074: title='Updating OrbStack', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 4854: title='OrbStack', on_screen=False, on_current_space=False, z_index=None, layer=0
- Raycast (pid 1061): 1 window(s)
  - window_id 47: title='Main Window', on_screen=False, on_current_space=None, z_index=None, layer=8
- WebThumbnailExte (pid 89594): 1 window(s)
  - window_id 239: title='', on_screen=False, on_current_space=None, z_index=None, layer=0
- WindowManager (pid 835): 7 window(s)
  - window_id 4927: title='App Icon Window', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 4905: title='App Icon Window', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 1306: title='Gesture Blocking Overlay', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 88: title='Gesture Blocking Overlay', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 68: title='Gesture Blocking Overlay', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 1026: title='Gesture Blocking Overlay', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 204: title='Gesture Blocking Overlay', on_screen=False, on_current_space=False, z_index=None, layer=0
- nsattributedstringagent (pid 50179): 2 window(s)
  - window_id 5009: title='', on_screen=False, on_current_space=None, z_index=None, layer=0
  - window_id 334: title='', on_screen=False, on_current_space=None, z_index=None, layer=0
- 访达 (pid 871): 2 window(s)
  - window_id 2342: title='', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 2336: title='/Users/yheng/projects/openai-responses-proxy-rust/rust/crates/serving', on_screen=False, on_current_space=False, z_index=None, layer=0
- 豆包输入法 (pid 51591): 2 window(s)
  - window_id 4695: title='超级联想', on_screen=False, on_current_space=None, z_index=None, layer=0
  - window_id 4694: title='超级联想', on_screen=False, on_current_space=None, z_index=None, layer=0
- 贝锐向日葵 (pid 1011): 2 window(s)
  - window_id 76: title='', on_screen=False, on_current_space=False, z_index=None, layer=0
  - window_id 75: title='向日葵远程控制', on_screen=False, on_current_space=False, z_index=None, layer=0
- 闪连 VPN (pid 1067): 1 window(s)
  - window_id 49: title='闪连 VPN', on_screen=False, on_current_space=False, z_index=None, layer=0

## Frontmost window

- Frontmost application: Claude (pid 34686, "active": true in cua-driver list_apps)
- Frontmost window title: "Claude" (window_id 3637, is_on_screen true, on_current_space true, z_index 0)
- The only other on-screen window on the current space is Claude window_id 3653 with an empty title (z_index 1).
