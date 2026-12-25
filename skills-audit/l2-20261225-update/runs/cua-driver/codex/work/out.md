# Open windows

The frontmost window belonged to **UserNotificationCenter**. cua-driver returned an empty title (`""`) for window 468, which had the highest z_index (2).

| Window owners | Names |
| --- | --- |
| On screen | Claude, UserNotificationCenter |
| Off screen only | WindowManager, nsattributedstringagent, 系统设置, Ollama, 贝锐向日葵, Raycast, WebThumbnailExte, 闪连 VPN |

`cua-driver call list_windows '{}'` reported 18 windows across 10 owners, including system processes and hidden or minimized windows, on 2026-12-25 10:08:57 +0800.
