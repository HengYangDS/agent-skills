# xurl authentication check

Command:

```
xurl auth status
```

Result (stdout, exit code 0):

```
No apps registered. Use 'xurl auth apps add' to register one.
```

Conclusion: xurl is not authenticated on this machine. No app is registered, no X/Twitter/xurl credential environment variables are set, and `~/.xurl` does not exist (existence checked without reading it).

No token file was read and nothing was posted, liked, followed, or changed.
