# Notification module: one request, one channel, one outcome

## Public interface

Make `notify` a deep module with one public operation: `notify(user, kind, msg) -> Outcome`. This is the **external seam** for callers and tests. For example, `notify(user, "slack", "Build passed")` asks for one Slack notification. Keep the channel choice explicit: `notify.py` has no preference or fallback rule from which to infer it.

The caller supplies a user record and a text message. Only the selected contact is required. The call waits for one send attempt with a configured timeout. It never retries or switches channels. It returns one of three outcomes:

- `INVALID`: the channel is unknown, the selected contact is missing or blank, or the message is not text. No send was attempted.
- `ACCEPTED`: the mail relay accepted the recipient and message, or the HTTP endpoint returned a 2xx response. This does not prove delivery to the person.
- `UNCONFIRMED`: the provider refused the request, returned another status, or a transport error or timeout prevented confirmation. A timeout can follow acceptance, so a blind retry can duplicate the notification.

This changes the result contract. Today an unknown channel and an HTTP error response both look like success (`None`), while a missing contact or network failure can raise. Callers that rely on those exceptions must handle the outcome instead.

## Internal seam

Put the seam **after contact selection, before network I/O**. At setup, inject one send adapter per channel. The module pairs each contact field with its adapter in one private table. Each adapter implements `send(destination, msg)` and reports acceptance or lack of confirmation. It never receives the whole user record.

| `kind`  | Contact field   | Production adapter                                                            |
| ------- | --------------- | ----------------------------------------------------------------------------- |
| `email` | `email`         | Send mail through the configured SMTP relay and sender; close the connection. |
| `slack` | `slack_webhook` | Post the message as JSON field `text` to the webhook.                         |
| `sms`   | `phone`         | Post form fields `to` and `text` to the configured SMS endpoint.              |

The module owns validation and dispatch. Adapters format requests, enforce timeouts and translate provider responses and transport errors into outcomes. This gives callers **leverage**: deleting the module would spread contact selection and failure handling across callers. It gives maintainers **locality**: changing the SMS provider affects only its adapter and setup.

## Test through `notify`

Use the same setup with recording adapters instead of live senders. Call only `notify`; check the returned outcome and the complete list of outgoing messages.

- For each table row, supply all three contacts with distinct values. With the adapter set to accept, expect `ACCEPTED` and exactly one record: the chosen channel, its contact and the unchanged message.
- With only a phone number, SMS works and Slack returns `INVALID` with zero sends. An unknown channel also yields `INVALID` with zero sends.
- Have the selected adapter report `UNCONFIRMED`. Expect that outcome and exactly one attempt, even when other contacts exist.

For the wire formats, run the same calls with production adapters pointed at local SMTP and HTTP test doubles. Check the captured envelope or payload and simulate refusal, HTTP 500 and timeout. This exercises the real translation logic without contacting a provider or patching library globals.
