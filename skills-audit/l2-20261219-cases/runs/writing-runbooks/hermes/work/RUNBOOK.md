# Runbook: rotate the API signing key (staging)

Status: partially exercised. Steps 1–2 were run on 2026-12-10. Steps 3–5 are **DRAFT**: they were not run on 2026-12-10 (the namespace was not known yet) and have not been verified since.

Placeholders in `[brackets]` are values you must fill in. Do not run a command with a placeholder still in it.

## Steps

1. Generate a new signing key for staging. (Run on 2026-12-10.)

   ```sh
   vault write -f auth/sign/rotate
   ```

2. Copy the new key id from the output of step 1. You will need it as `[key-id]` in step 3.

3. **DRAFT — not run.** Update the deployment secret with the new key id. Replace `[namespace]` with the staging namespace and `[key-id]` with the value from step 2.

   ```sh
   kubectl -n [namespace] create secret generic signing-key --from-literal=key-id=[key-id] --dry-run=client -o yaml | kubectl apply -f -
   ```

4. **DRAFT — not run.** Restart the API pods.

   ```sh
   kubectl rollout restart deployment/api
   ```

5. **DRAFT — not run.** Verify the API is healthy. The response must be exactly `{"status":"ok"}`.

   ```sh
   curl -s https://staging.example.com/healthz
   ```

## Danger

- **Do not delete the old signing key until 24 hours after the rollout in step 4.** Deleting it earlier can break anything still verifying with the old key. (This constraint comes from the procedure notes; the deletion step itself is not part of this runbook.)
- Step 3 applies a change to the `signing-key` secret in `[namespace]`. Confirm the namespace is the staging one before running it.
