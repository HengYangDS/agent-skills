# A deeper module for `notify.py`

## What is wrong with the current shape

`notify(user, kind, msg)` is shallow in the wrong places and leaks in the rest:

- The caller must know the channel *and* which field of a loose `user` dict that channel reads. Adding a channel edits the caller's data and this function.
- The outside world is imported at the top (`smtplib`, `requests`) and called inline, with the sender address and the SMS URL hard-coded. There is no place to substitute anything, so tests would have to monkeypatch libraries.
- Nothing checks the inputs or the outcome: a missing key raises `KeyError` mid-send, `requests.post` ignores a 500, and SMTP sockets are never closed. Callers get `None` whether it worked or not.

## The module

One module, `notifications`, with two public names: a value and a sender.

```python
@dataclass(frozen=True)
class Recipient:
    channel: str      # "email" | "slack" | "sms"
    address: str      # email address, webhook URL, or phone number

class Notifier:
    def __init__(self, transports: Mapping[str, Transport]): ...
    def send(self, recipient: Recipient, message: str) -> None: ...
```

That is the whole surface. The caller picks a recipient and a message; it never names a transport, never touches a socket, and never builds a payload.

### What the module hides

- **Channel routing.** `send` looks up `transports[recipient.channel]`; an unknown channel raises `UnknownChannel` before any I/O.
- **Addressing and payload shape.** Each transport receives `(address, message)` and knows that Slack wants `{"text": ...}` and SMS wants a form field.
- **Configuration.** The sender address, SMTP host and SMS endpoint are arguments to the transport constructors (read once at composition time), not literals in the send path.
- **Failure semantics.** `send` raises `DeliveryError(channel, cause)` for any transport failure, so the caller gets one exception type regardless of channel. HTTP status is checked with `raise_for_status()`; SMTP uses a `with` block.
- **Resource lifetime.** Connections are opened and closed inside the transport call.

## Where the seam goes

The seam is the one-method boundary between routing and delivery:

```python
class Transport(Protocol):
    def deliver(self, address: str, message: str) -> None: ...
```

On the inside: `Notifier.send` — routing, validation, error wrapping. It is pure logic over a dict and a string, with no I/O of its own.

On the outside: three adapters, each a thin translation of `deliver` into one library call.

- `EmailTransport(host, sender)` → `smtplib.SMTP`
- `SlackTransport()` → `requests.post(webhook, json=...)`
- `SmsTransport(endpoint)` → `requests.post(endpoint, data=...)`

A new channel is a new `Transport` class plus one entry in the mapping passed to `Notifier`; `Notifier` and every caller stay untouched. Nothing else joins here yet — no retries, templating, fallback channels or queues — because the current callers do not need them.

## Composition

The wiring lives in one place, for example a factory the application calls once:

```python
notifier = Notifier({
    "email": EmailTransport(host=cfg.smtp_host, sender=cfg.sender),
    "slack": SlackTransport(),
    "sms":   SmsTransport(cfg.sms_endpoint),
})
```

## How it becomes testable

- **Core logic, no network.** Pass a `FakeTransport` that records `(address, message)` calls (or raises on demand). Tests then assert: the right channel is chosen, the address and message arrive unchanged, an unknown channel raises `UnknownChannel` without calling any transport, and a transport exception surfaces as `DeliveryError` carrying the channel.
- **Adapters, one contract each.** Each real transport gets a small contract test against a local stand-in — `smtpd`/`aiosmtpd` on localhost, a one-route HTTP stub — checking the exact request shape (JSON body, form fields, status handling, connection closed). No third-party service and no monkeypatching.
- **Callers.** Call sites shrink to `notifier.send(Recipient("email", user.email), msg)`; the `user` dict no longer has to carry every channel's field for every call.

## Trade-off

One extra type (`Transport`) and one mapping replace the `if/elif` chain. The cost is a constructor call at startup; the gain is that the only code that knows about SMTP or HTTP is three small classes, and the decision logic can be tested in milliseconds.
