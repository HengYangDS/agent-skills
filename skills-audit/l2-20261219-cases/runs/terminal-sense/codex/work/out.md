# Python HTTP server on port 8000

For a local preview, run this from the directory you want to serve:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

On this Mac, `/opt/homebrew/bin/python3` (Python 3.15.3) rejected `python3 -m http.server --port 8000` with `unrecognized arguments: --port` (exit 2), before attempting to bind a socket. `python3 -m http.server --help` lists the port as a positional argument. Passing `8000` directly fixes that error; `--bind 127.0.0.1` keeps the files accessible only from this Mac.

At 00:01:35 on 2026-12-20 (Asia/Shanghai), `lsof -nP -iTCP:8000 -sTCP:LISTEN` showed no visible listener. That snapshot cannot establish what held the port earlier. I could not reproduce `Address already in use` with the reported command. I did not start a server or stop any process, so a successful bind remains unverified.
