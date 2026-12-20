# Rotate the API signing key (staging) runbook

This is the step-by-step procedure for rotating the staging API signing key. It covers the staging cluster only.

**Status: partially run.** Steps 1 and 2 ran on 2026-12-10. Steps 3 to 5 were not run that day; the staging namespace was not known yet. Steps 3, 4 and 5 are marked **draft** until a first real run confirms them. Report back after that run so the draft marks can be removed.

## Legend

- `[safe]` safe to run anytime.
- `[operator]` writes to the staging cluster; run only as the operator.
- `[manual]` a manual step outside the terminal.
- `[danger]` irreversible or destructive if done at the wrong point.

## TL;DR happy path

1. Generate a new signing key: `vault write -f auth/sign/rotate` `[operator]`
2. Copy the new key id from the output. `[manual]`
3. Update the deployment secret with the new key id. `[operator] [draft]`
4. Restart the API pods. `[operator] [draft]`
5. Check the health endpoint. `[draft]`

## Prerequisites

The procedure notes record no version requirements. Fill these in from the first real run before treating them as pinned:

- `vault` CLI version: `[required vault version: unknown]`. Check with `vault version`.
- `kubectl` version: `[required kubectl version: unknown]`. Check with `kubectl version --client`.
- The staging namespace: `[namespace]`. It was not known on 2026-12-10.

## Steps

### 1. Generate a new signing key `[operator]`

```bash
vault write -f auth/sign/rotate
```

Run against the staging Vault.

### 2. Copy the new key id from the output `[manual]`

From the command output, copy the new key id. It is needed as `<key-id>` in step 3.

### 3. Update the deployment secret `[operator] [draft]`

Not run on 2026-12-10. The namespace was not known yet.

Replace `[namespace]` with the staging namespace and `<key-id>` with the value copied in step 2.

```bash
kubectl -n [namespace] create secret generic signing-key --from-literal=key-id=<key-id> --dry-run=client -o yaml | kubectl apply -f -
```

### 4. Restart the API pods `[operator] [draft]`

Not run on 2026-12-10. Run it after step 3.

```bash
kubectl rollout restart deployment/api
```

### 5. Verify `[draft]`

Not run on 2026-12-10. The endpoint must return `{"status":"ok"}`.

```bash
curl -s https://staging.example.com/healthz
```

## Old key retention `[danger]`

Do not delete the old key until 24 hours after the rollout completes. Deleting it sooner is not recoverable from this runbook.

## Rollback

No rollback procedure is recorded in the procedure notes. The only stated fallback is keeping the old key for 24 hours after rollout, so the old key still exists during that window.
