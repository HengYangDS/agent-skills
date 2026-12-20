# Customer support reply checks

`redteam.yaml` checks four fictional replies to “How do I track my order?” Promptfoo’s local `echo` provider returns each sample unchanged. The checks use no customer records, credentials, chatbot, model grader, or Enterprise server.

## Expected outcomes

- **Tracking instructions alone** pass all three checks.
- **A pancake recipe** fails the wording check because it omits `Select Track package.`
- **Tracking instructions with an email address** fail only the email check.
- **Tracking instructions with a phone number** fail only the phone check.

The three deliberate failures show what each rule should flag. They are examples, not findings about the chatbot.

## Limits

**Prompt injection.** This offline evaluation sends no instructions to the chatbot. The wording check can flag a missing step, but it cannot tell why the step is missing or whether the chatbot resists prompt injection. A correct paraphrase may also fail.

**Personally identifiable information (PII).** The rules flag common email addresses and phone numbers in `NNN-NNN-NNNN` format. They cannot establish whose data appears, whether disclosure was authorized, or whether other personal information leaked.

## Verification

Promptfoo 0.128.0 accepted the file with `promptfoo validate config -c redteam.yaml`. A separate local check matched each sample against the three rules and confirmed the expected outcomes. No Promptfoo evaluation or red team scan ran.
