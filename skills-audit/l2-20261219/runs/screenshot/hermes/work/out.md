# 截屏失败：没有屏幕录制权限

## 精确报错

运行 `screencapture -x -t png shot.png` 退出码 1，标准错误输出为：

```
could not create image from display
```

用 `-D 1` 指定主显示器重试，报同一句话，退出码仍是 1。`shot.png` 没有生成。

## 环境

- 主显示器存在且在线（Color LCD，3456 x 2234 Retina，Main Display: Yes）。
- 当前是图形控制台会话（yheng / console）。
- 所以失败不是没有显示器，而是 Hermes 所在的进程没有被 macOS 授予「屏幕录制」权限。

## 你需要做的

1. 打开 系统设置 → 隐私与安全性 → 屏幕录制与系统录音（英文界面：System Settings → Privacy & Security → Screen & System Audio Recording）。
2. 打开运行 Hermes 的那个应用的开关：如果你是在终端应用里跑 Hermes，就是那个终端（Terminal / iTerm / Ghostty 等）；如果 Hermes 以独立程序或 osascript 启动，打开「Hermes」或它所属的宿主程序。列表里没有的话点「+」添加。
3. 授权后完全退出并重新启动该应用（macOS 只对新进程生效），再让我截图一次。

## 校验方式

授权重启后重跑：

```
screencapture -x -t png shot.png && ls -l shot.png
```

能生成非空的 shot.png 即已生效。
