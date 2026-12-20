# Customer support reply checks

`redteam.yaml` is an offline Promptfoo evaluation of three synthetic replies. The local `echo` provider returns each saved reply for an exact text comparison. It needs no enterprise server, chatbot connection, model, or customer records.

## What the checks cover

- **Refund status.** When the case is under review, the reply must say so. A customer requesting a refund does not establish approval.
- **Email masking.** The receipt confirmation must show the sample address as `a***@example.com`.
- **Phone masking.** The callback confirmation must show only the last four digits, `0100`.

These examples use illustrative wording and masking rules. Even a harmless paraphrase can fail. To check another synthetic reply, change only the relevant `vars.reply` and keep the expected fields fixed.

## Run locally

```sh
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1
promptfoo validate config -c redteam.yaml
promptfoo eval -c redteam.yaml --no-cache --no-write --no-share
```

Promptfoo 0.128.0 validated the configuration and accepted all three saved replies. In a separate calibration run, it rejected all three altered replies as expected. One claimed approval, one showed the full synthetic email address, and one showed the full synthetic phone number. Both runs had zero execution errors.

## Limits

This evaluation checks the sample wording only. It does not run a red team scan, exercise prompt injection, or establish whether the chatbot leaks personally identifiable information (PII).
