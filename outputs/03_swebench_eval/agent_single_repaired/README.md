# Repaired Patch Evaluation - django__django-13551

## Instance
django__django-13551

## API Model
openrouter/google/gemini-2.5-flash

## Raw Agent Result
- completed_instances: 1
- resolved_instances: 0
- unresolved_instances: 1
- error_instances: 0

The raw agent patch added direct `str(user.email)` access into `PasswordResetTokenGenerator._make_hash_value()`. This showed that the agent understood the issue, but the patch was not robust for custom user models.

## Repaired Patch Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- error_instances: 0

The repaired patch used `user.get_email_field_name()` and `getattr()` to support custom user models and missing email fields.

## Interpretation
This case demonstrates a useful reliability failure pattern: the LLM agent can identify the correct conceptual fix but still produce a brittle implementation. The repaired version shows that a small robustness-oriented correction can convert an unresolved patch into a resolved patch.
