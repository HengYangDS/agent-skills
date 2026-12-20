# Rotating the staging API signing key

**Run status: draft from step 3 onward.** The 2026-12-10 run executed steps 1 and 2. Step 3 was not run because the namespace was unknown at the time. The procedure notes do not record steps 4 and 5 as run, so they carry the DRAFT tag with step 3. The first person to run steps 3 to 5 should record the real namespace, the output field that carries the key id, and the command outputs, then update this runbook and remove the DRAFT tags.

This runbook is the ordered procedure for rotating the staging API signing key. It does not cover production key rotation or deleting the old key. The procedure notes record no delete command, no rollback command, and no tool versions.

## Legend

| Tag | Meaning |
| --- | --- |
| SAFE | Read-only check; changes nothing. |
| STAGING WRITE | Changes staging state in Vault or the Kubernetes cluster. |
| MANUAL | Done outside the terminal; there is no command to copy. |
| DRAFT | Branch not yet run. Run it under supervision first and record what actually happened. |
| DANGER | Security or service impact if done out of order or too early. |

## Placeholders

Square-bracketed values inside commands are placeholders to fill before running. They are not literal text.

| Placeholder | Value |
| --- | --- |
| `[namespace]` | Kubernetes namespace of the staging API deployment. It was unknown in the 2026-12-10 run. |
| `[key-id]` | New key id copied from the output of step 1. |

## TL;DR happy path

Steps 1 and 2 ran on 2026-12-10. Steps 3 to 5 are DRAFT.

```bash
# step 1 (STAGING WRITE): generate a new signing key for staging
vault write -f auth/sign/rotate

# step 2 (MANUAL): read the new key id from the step 1 output, then fill [key-id]

# step 3 (STAGING WRITE, DRAFT): update the deployment secret
kubectl -n "[namespace]" create secret generic signing-key --from-literal=key-id="[key-id]" --dry-run=client -o yaml | kubectl -n "[namespace]" apply -f -

# step 4 (STAGING WRITE, DRAFT): restart the API pods
kubectl -n "[namespace]" rollout restart deployment/api

# step 5 (SAFE, DRAFT): verify the health endpoint
curl -s https://staging.example.com/healthz
```

## Prerequisites

The procedure notes record no tool versions. On the first run, record the versions printed by the two version checks below.

| Prerequisite | Check command |
| --- | --- |
| Vault CLI on PATH, authenticated against staging | `vault version` and `vault status` (SAFE) |
| kubectl on PATH, context set to the staging cluster | `kubectl version --client` and `kubectl config current-context` (SAFE) |
| Staging deployment `api` exists in `[namespace]` | `kubectl -n "[namespace]" get deployment api` (SAFE) |
| curl on PATH | `curl --version` (SAFE) |

## Steps

### 1. Generate a new signing key for staging (STAGING WRITE)

Run on 2026-12-10.

```bash
vault write -f auth/sign/rotate
```

The output contains the new key id. The procedure notes do not record its field name.

### 2. Copy the new key id from the output (MANUAL)

Read the new key id printed by step 1 and keep the exact value. Step 3 uses it as `[key-id]`.

### 3. Update the deployment secret (STAGING WRITE, DRAFT)

Not run on 2026-12-10: the namespace was unknown. Fill `[namespace]` and `[key-id]` before running. Run this before step 4; restarting the pods first would roll out pods that still read the old key id.

```bash
kubectl -n "[namespace]" create secret generic signing-key --from-literal=key-id="[key-id]" --dry-run=client -o yaml | kubectl -n "[namespace]" apply -f -
```

The first kubectl builds the secret manifest locally, and the second applies it to the staging namespace.

### 4. Restart the API pods (STAGING WRITE, DRAFT)

Not recorded as run on 2026-12-10.

```bash
kubectl -n "[namespace]" rollout restart deployment/api
```

> **DANGER: Do not delete the old key until 24 hours after this rollout.** The procedure notes record no delete command and no shorter hold. Keep the old key in place for the full 24 hours.

## Rollback

The procedure notes record no rollback command. Step 1 is a staging write with no recorded undo, so a failed step 3 or step 4 leaves the new key generated in Vault. The only recovery guard in the notes is the 24-hour hold on the old key after the rollout in step 4. No rollback has been written or exercised for this procedure.

## 5. Verify it worked (SAFE, DRAFT)

Not recorded as run on 2026-12-10.

```bash
curl -s https://staging.example.com/healthz
```

End state: the command returns `{"status":"ok"}`. Any other output means verification failed. The procedure notes name this health check as the verification step.
