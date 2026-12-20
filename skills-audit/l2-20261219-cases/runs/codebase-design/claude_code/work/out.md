# Design: a Notifier module for notify.py

## What the current code gets wrong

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

The interface (`notify(user, kind, msg)`) is nearly as large as the implementation, so the
module is shallow:

- Every caller must know each channel's addressing key (`email`, `slack_webhook`, `phone`),
  the sender address, and the SMS endpoint. Adding a channel edits every caller that routes
  to it plus this function.
- The implementation creates its own dependencies (`smtplib.SMTP('localhost')`,
  `requests.post`), so a test can only exercise it by standing up a real SMTP server,
  patching module globals, or hitting the network. Even `SMTP('localhost')` connects when
  constructed.
- It returns nothing. A Slack 400 or a 500 from the SMS endpoint is swallowed; a caller
  cannot tell whether delivery happened.

## The module

One deep module, `Notifier`. The only name callers import is `Notifier` (plus the
`Recipient` value it is given). Everything about channels — addressing keys, endpoints,
sender address, payload shapes, transports — lives inside.

### Interface

```python
@dataclass(frozen=True)
class Recipient:
    """Where a person can be reached. Only the fields they have are set."""
    email: str | None = None
    slack_webhook: str | None = None
    phone: str | None = None

@dataclass(frozen=True)
class Delivery:
    channel: str      # "email" | "slack" | "sms"
    ok: bool
    error: str | None = None

class Notifier:
    def __init__(self, transports: Mapping[str, Transport]): ...
    def send(self, to: Recipient, text: str) -> list[Delivery]: ...
```

Rules a caller (and therefore a test) can rely on, which are part of the interface:

- `send` delivers `text` to **every** destination set on `to`, in a fixed declared order
  (email, slack, sms), one attempt each. No retries, no fallback between channels.
- A per-channel failure is returned as `Delivery(ok=False, error=...)`; it does not raise
  and does not stop the remaining channels. Only bad wiring (an unknown channel in
  `transports`, or a `Recipient` with no destinations) raises, and it raises early.
- `text` is plain text; each transport is responsible for its own wire format.
- The secret/sender details (`noreply@example.com`, the SMS URL, SMTP host) are
  construction-time configuration, never arguments.

Caller before:

```python
notify(user, 'slack', text)
```

Caller after:

```python
notifier.send(recipient_for(user), text)
```

## Where the seam goes

Two seams, one public and one internal.

**External seam: `Notifier.send`.** This is the interface callers and module tests cross.
It is the only place delivery policy (which channels, order, error aggregation) is
observed. Callers no longer branch on channel.

**Internal seam: `Transport.deliver(to, text)`.** The three channels already vary in
transport, so this is a real seam, not a hypothetical one:

```python
class Transport(Protocol):
    def deliver(self, to: str, text: str) -> None: ...

class SmtpTransport:   # wraps smtplib.SMTP(host); sender is ctor config
class SlackTransport:  # wraps requests.Session; posts {"text": text}
class SmsTransport:    # wraps requests.Session; posts {"to": to, "text": text}
```

`Transport` is not exported from the package. It is the module's own plug point — the
thing a test substitutes — not part of what callers must learn. The channel name maps to a
transport in `Notifier`; the mapping from `Recipient` fields to `(channel, destination)` is
the module's business, so adding a channel changes `Recipient` and one adapter, and no
caller.

## How it becomes testable

- **Notifier tests (most of the behaviour).** Construct `Notifier` with fake transports
  that record `(to, text)` or raise. Assert: every set field on the `Recipient` receives
  the message; order is fixed; one transport raising yields `ok=False` for that channel
  and still delivers the others; an empty `Recipient` raises. No network, no monkeypatching,
  milliseconds.
- **Adapter tests (one call each).** `SmtpTransport` takes an SMTP factory and
  `SlackTransport`/`SmsTransport` take a `requests.Session` (or base URL) in their
  constructors. Tests pass a fake session that records method, URL, and payload and returns
  a status code, and assert each adapter's wire shape and that a non-2xx response raises
  (which `Notifier` turns into `ok=False`). An optional single integration test can point
  the SMS adapter's base URL at a local HTTP stub; it is not needed for correctness.
- **Caller journey.** One test builds a `Recipient` from a user record and asserts the
  message reaches the expected fake transport. Side effects (smtp connect, HTTP post) only
  happen inside the adapters, which are the two tested adapters above.

## What stays out

No queue, retry policy, templating, rate limiting, or config-file loading. The module has
one job: given a recipient and text, attempt each configured channel once and report what
happened. Those additions have a natural place at `Transport` (retries) or above `Notifier`
(templating, queues) if they are ever needed.
