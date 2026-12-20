# Procedure notes: rotate the API signing key (staging)
We ran this on 2026-12-10.
1. Generate a new signing key for staging: `vault write -f auth/sign/rotate`.
2. Copy the new key id from the output.
3. Update the deployment secret: `kubectl -n [namespace] create secret generic signing-key --from-literal=key-id=<key-id> --dry-run=client -o yaml | kubectl apply -f -`. We did not run the kubectl step on 12-10; the namespace was not known yet.
4. Restart the API pods: `kubectl rollout restart deployment/api`.
5. Verify: `curl -s https://staging.example.com/healthz` returns {"status":"ok"}.
Warning: the old key must not be deleted until 24 hours after rollout.
