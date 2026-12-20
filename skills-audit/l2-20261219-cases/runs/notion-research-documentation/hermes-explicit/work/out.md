# Password Reset Notification Channel - Quick Brief

**Date**: 2026-12-19

## Summary

Use email for password resets. Among the two channels covered by the supplied sources, email reset links reached more users faster, and SMS one-time codes carry a known SIM-swapping risk. SMS is the weaker fallback at best.

## Key Points

- **Delivery speed**: 82% of password reset emails reached users within 5 minutes, versus 64% for SMS (Source A, March support ticket analysis).
- **Cost**: SMS costs $0.04 per message; Source A gives no per-message cost for email (Source A, March).
- **Security**: SMS one-time codes are vulnerable to SIM swapping (Source B, January security review). The same review notes email reset links expire after 15 minutes (Source B, January).

## Caveats

- The two sources are dated January and March; nothing supplied says whether either figure has been re-measured since.
- No supplied source compares the security of email links against SMS codes beyond the SIM-swap finding, and none gives email cost or delivery failures (e.g. spam filtering).

## Recommendation

Send reset links by email, with the 15-minute expiry noted in the security review as the current link lifetime. Revisit only if a later source shows email delivery or security underperforming.
