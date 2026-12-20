# Deepening `notify`

Current code (`notify.py`):

```python
def notify(user, kind, msg):
    if kind == 'email':
        s = smtplib.SMTP('localhost')
        s.sendmail('noreply@example.com', user['email'], msg)
    elif kind == 'slack':
        requests.post(user['slack_webhook'], json={'text': msg})
    elif kind == 'sms':
        requests.post('https://sms.example/send', data={'to': user['phone'], 'text': msg})
```

It is a shallow module: the interface is a three-way branch, and behind it
almost nothing is hidden. Each caller must know which `kind` strings exist and
which key of `user` each one reads. Failures are inconsistent — SMTP errors
raise, Slack and SMS silently ignore a 500, and the SMTP connection is never
closed. There is no seam: `smtplib.SMTP` and `requests.post` are constructed
inside the function, so the only way to test it is to monkeypatch the modules.

## Proposed module

One module, `Notifier`, with one method:

```python
class DeliveryError(Exception):
    """Raised when the chosen channel could not deliver. Carries `channel`."""

class Notifier:
    def __init__(self, transports: dict[str, Transport]): ...
    def notify(self, user: User, msg: str) -> None: ...
```

`User` carries the channel and its address as one value, e.g.
`User(channel="email", address="a@b.c")`; the same table maps channel name to
transport. The caller no longer passes `kind`, and no longer picks the field
(`user['email']`, `user['phone']`, `user['slack_webhook']`) — it hands over the
user and the message.

```python
notifier = Notifier({"email": EmailTransport("localhost", "noreply@example.com"),
                     "slack": SlackTransport(), "sms": SmsTransport()})
notifier.notify(alice, "Deploy finished")
```

Interface facts a caller must know:

- `notify` returns `None` on success and raises `DeliveryError` (with `channel`
  and the underlying cause) on any failure — a refused SMTP connection, a
  non-2xx Slack/SMS response, an unknown channel, a missing address.
- Nothing about how a message is framed for a channel is visible: the Slack
  JSON body, the SMS form fields, the email envelope are each the transport's
  business.
- Connections are opened and closed within the call; callers never see an SMTP
  object.

## Seam

The seam is the `Transport` port, placed at the module's edge and injected into
the constructor:

```python
class Transport(Protocol):
    def send(self, address: str, msg: str) -> None: ...
```

The three channels are true external dependencies (SMTP, Slack, SMS HTTP), so
this is a ports-and-adapters seam: the module owns the routing and error
policy; the transport owns the wire format.

Adapters:

- `EmailTransport`, `SlackTransport`, `SmsTransport` — production.
- `RecordingTransport` (in tests) — appends `(address, msg)` to a list, or
  raises a chosen exception to simulate a failed send.

Two adapters per channel (real + recording), so the seam is real, not
indirection. `Notifier` itself stays one small module; the adapters are thin
and hold no policy.

## What the implementation hides

- Routing: channel name → transport, and channel → address lookup, in one table.
- Per-channel message framing.
- Connection lifecycle (the SMTP connection is closed even on error).
- Uniform failure: every transport error becomes `DeliveryError`; no channel
  fails silently anymore.

## Testability

Tests cross the same interface callers use — no monkeypatching:

```python
t = RecordingTransport()
notifier = Notifier({"email": t})
notifier.notify(User("email", "a@b.c"), "hi")
assert t.sent == [("a@b.c", "hi")]

failing = Notifier({"email": FailingTransport(OSError("refused"))})
with pytest.raises(DeliveryError) as e:
    failing.notify(User("email", "a@b.c"), "hi")
assert e.value.channel == "email"

with pytest.raises(DeliveryError):
    notifier.notify(User("pager", "123"), "hi")   # unknown channel
```

The transport adapters get their own small tests against a local SMTP/HTTP
stub; the routing, error-wrapping and lookup logic is covered entirely through
`Notifier.notify` with the recording transport. Tests assert observable
outcomes (what was sent where, what was raised), so they survive any internal
rework.

## Trade-offs and scope

- **Leverage**: callers lose the `kind` argument and the per-channel field
  names; one error type replaces three behaviours.
- **Cost**: `User` must carry `channel` and `address`; if callers genuinely
  need to force a channel per message (same user, two channels), add an
  optional `channel=` override to `notify` — not built now.
- **Not added**: retries, templating, batching. Nothing in the current code
  needs them.
- **Assumption**: a user has one preferred channel. If users hold several
  addresses (both email and phone), the `User` shape changes to a mapping, and
  the lookup table still owns the choice.
