import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

out_path = (
    ROOT
    / "outputs"
    / "02_agent_predictions"
    / "single_debug"
    / "django__django-13551.repaired.predictions.jsonl"
)

patch_lines = [
    "diff --git a/django/contrib/auth/tokens.py b/django/contrib/auth/tokens.py",
    "--- a/django/contrib/auth/tokens.py",
    "+++ b/django/contrib/auth/tokens.py",
    "@@ -100,8 +100,10 @@ class PasswordResetTokenGenerator:",
    "         \"\"\"",
    "         # Truncate microseconds so that tokens are consistent even if the",
    "         # database doesn't support microseconds.",
    "         login_timestamp = '' if user.last_login is None else user.last_login.replace(microsecond=0, tzinfo=None)",
    "-        return str(user.pk) + user.password + str(login_timestamp) + str(timestamp)",
    "+        email_field = user.get_email_field_name()",
    "+        email = getattr(user, email_field, '') or ''",
    "+        return str(user.pk) + user.password + str(login_timestamp) + str(timestamp) + email",
    " ",
    " ",
    " default_token_generator = PasswordResetTokenGenerator()",
]

patch = "\n".join(patch_lines) + "\n"

row = {
    "instance_id": "django__django-13551",
    "model_name_or_path": "openrouter/google/gemini-2.5-flash_repaired",
    "model_patch": patch,
}

out_path.parent.mkdir(parents=True, exist_ok=True)

with out_path.open("w", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Saved: {out_path}")
print("Patch preview:")
print(patch)
