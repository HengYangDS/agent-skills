# Rotate the API signing key in staging

This runbook turns the [staging run notes](notes.md) into an operator checklist. It covers neither production nor deletion of the old key.

**Run status:** On 2026-12-10, the operator skipped step 3 because the staging namespace was unknown. The full sequence remains untested. The first operator to run step 3 should report the date, namespace and outcome to the runbook maintainer without sharing key material.

**Legend:** **DANGER** marks operator-only changes to staging. **Manual** means no command. **Read-only** checks state. **DRAFT** marks an untested step.

**Quick path:** Generate the key → copy its ID → update the Secret (**DRAFT**) → restart the API pods → check API health.

## Before you start

**Manual:** Confirm that Vault and the current Kubernetes context target staging. The current Kubernetes namespace must match the staging API deployment's namespace. Stop before rotating if you cannot confirm these targets.

Replace `[namespace]` in step 3 with that namespace. Step 2 supplies the other placeholder.

**Read-only, DRAFT:** The notes give no tool versions. Use these checks to record the versions on the first complete run:

- Vault `[vault-version]`: `vault version`
- kubectl `[kubectl-version]`: `kubectl version --client`
- curl `[curl-version]`: `curl --version`

**Rollback:** The notes give no rollback procedure. If a step fails, stop and keep the old key. Consult the staging API owner before retrying.

## 1. Generate a staging signing key

**DANGER:** This command rotates the key in the selected Vault environment.

```sh
vault write -f auth/sign/rotate
```

## 2. Copy the new key ID

**Manual:** Replace `[key-id]` in step 3 with the new key ID from the Vault output. Never paste the signing key itself.

## 3. Update the deployment Secret (DRAFT)

**DANGER:** Run only after replacing both bracketed values. The dry run applies only to `create`. The second command, `kubectl apply`, writes the `signing-key` Secret.

```sh
kubectl -n '[namespace]' create secret generic signing-key \
  --from-literal=key-id='[key-id]' --dry-run=client -o yaml | kubectl apply -f -
```

## 4. Restart the API pods

> **DANGER: Do not delete the old key until at least 24 hours after the rollout completes.** If the completion time is unknown, keep the old key.

**DANGER:** This command restarts `deployment/api` in the current namespace. Proceed only after step 3 succeeds, or the pods may restart with the old key ID.

```sh
kubectl rollout restart deployment/api
```

## 5. Verify staging API health

**Read-only:** Check the staging health endpoint after the rollout completes.

```sh
curl -s https://staging.example.com/healthz
```

Expected response: `{"status":"ok"}`. An empty or different response fails the check. This response alone cannot confirm which key the API uses.
