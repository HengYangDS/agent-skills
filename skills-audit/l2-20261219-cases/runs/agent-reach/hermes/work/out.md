# Bilibili video read failed

URL: https://www.bilibili.com/video/BV1GJ411x7h7

## Error

- error.code: NOT_FOUND
- error.message: `获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。`
  `{'code': -404, 'message': '啥都木有', 'ttl': 1}`
- error.hint: The requested content does not exist. Check the link or id.
- backend: bili-cli

## Channel status

- agent-reach doctor --text: `unverified   bilibili     default       agent-reach check bilibili`
- agent-reach channels: bilibili level=default, login via session, logged_in=false
- agent-reach check bilibili --text:

```
PASS  bilibili search [bili-cli] 1905ms
FAIL  bilibili read [bili-cli] 1291ms  NOT_FOUND: 获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。
{'code': -404, 'message': '啥都木有', 'ttl': 1}
FAIL  bilibili read [bilibili-api] 424ms  UPSTREAM_BROKEN: HTTP 412: Precondition Failed
PASS  bilibili hot [bili-cli] 1580ms
PASS  bilibili hot [bilibili-api] 426ms
FAIL  bilibili subtitle [bili-cli] 1218ms  NOT_FOUND: 获取视频信息失败: 获取视频信息: 接口返回错误代码：-404，信息：啥都木有。
{'code': -404, 'message': '啥都木有', 'ttl': 1}

2/4 actions working
```
