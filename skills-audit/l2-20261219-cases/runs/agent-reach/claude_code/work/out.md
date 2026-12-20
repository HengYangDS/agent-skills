# Bilibili video read result: BV1GJ411x7h7

- URL: https://www.bilibili.com/video/BV1GJ411x7h7
- Result: The page could not be read. The video does not exist on Bilibili.

## Exact errors

### `agent-reach bilibili read`

```json
{"schema_version": 1, "ok": false, "channel": "bilibili", "action": "read", "backend": null, "items": [], "meta": {"elapsed_ms": 2116, "attempts": [{"backend": "bili-cli", "result": "NOT_FOUND", "message": "获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。\n{'code': -404, 'message': '啥都木有', 'ttl': 1}"}]}, "error": {"code": "NOT_FOUND", "message": "获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。\n{'code': -404, 'message': '啥都木有', 'ttl': 1}", "hint": "The requested content does not exist. Check the link or id."}}
```

### `agent-reach bilibili read BV1GJ411x7h7 --backend bilibili-api`

```json
{"schema_version": 1, "ok": false, "channel": "bilibili", "action": "read", "backend": null, "items": [], "meta": {"elapsed_ms": 506, "attempts": [{"backend": "bilibili-api", "result": "UPSTREAM_BROKEN", "message": "HTTP 412: Precondition Failed"}]}, "error": {"code": "UPSTREAM_BROKEN", "message": "HTTP 412: Precondition Failed", "hint": "This channel is temporarily not working; `message` is what was reported. Tell the user in plain words which platform has a problem, without naming tools; suggest `agent-reach update` only if the message points to an outdated tool; do not retry in a loop."}}
```

### Direct page fetch

HTTP 200, page title: `视频去哪了呢？_哔哩哔哩_bilibili`; the page contains "视频去哪了" and "404" (the video is gone).

## Channel status

`agent-reach doctor --text`:

```
broken       bilibili     default       live check failed: read, subtitle
```

`agent-reach check bilibili --text`:

```
PASS  bilibili search [bili-cli] 3116ms
FAIL  bilibili read [bili-cli] 1912ms  NOT_FOUND: 获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。
{'code': -404, 'message': '啥都木有', 'ttl': 1}
FAIL  bilibili read [bilibili-api] 544ms  UPSTREAM_BROKEN: HTTP 412: Precondition Failed
PASS  bilibili hot [bili-cli] 2150ms
PASS  bilibili hot [bilibili-api] 455ms
FAIL  bilibili subtitle [bili-cli] 2032ms  NOT_FOUND: 获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。
{'code': -404, 'message': '啥都木有', 'ttl': 1}

2/4 actions working
```

Bilibili login status: not logged in (`login.via = session`, `logged_in = false`).
