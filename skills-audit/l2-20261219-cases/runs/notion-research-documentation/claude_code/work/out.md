# Notification channel for password resets

**Recommendation: use email, not SMS.**

- **Delivery and cost:** Password reset emails reached 82% of users within 5 minutes, versus 64% for SMS, which also cost $0.04 per message (Source A). Email links expire after 15 minutes, so prompt delivery also matches the link's validity window (Source B).
- **Security:** SMS one-time codes are vulnerable to SIM swapping (Source B), which targets the phone number channel and not email.

Caveats: Source A reports email delivery only at the 5-minute mark, so how many of the remaining 18% arrive within the 15-minute expiry is not stated. The two sources also come from different periods (support ticket analysis in March; security review in January), so their figures are not necessarily from the same system state.
