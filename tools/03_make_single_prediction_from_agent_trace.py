import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

out_path = ROOT / "outputs" / "02_agent_predictions" / "single_debug" / "django__django-13551.predictions.jsonl"

patch = """diff --git a/django/contrib/auth/tokens.py b/django/contrib/auth/tokens.py
--- a/django/contrib/auth/tokens.py
+++ b/django/contrib/auth/tokens.py
@@ -101,7 +101,7 @@ class PasswordResetTokenGenerator:
         # Truncate microseconds so that tokens are consistent even if the
         # database doesn't support microseconds.
         login_timestamp = '' if user.last_login is None else user.last_login.replace(microsecond=0, tzinfo=None)
-        return str(user.pk) + user.password + str(login_timestamp) + str(timestamp)
+        return str(user.pk) + user.password + str(login_timestamp) + str(timestamp) + str(user.email)
 
 
 default_token_generator = PasswordResetTokenGenerator()
"""

row = {
    "instance_id": "django__django-13551",
    "model_name_or_path": "openrouter/google/gemini-2.5-flash",
    "model_patch": patch,
}

out_path.parent.mkdir(parents=True, exist_ok=True)

with out_path.open("w", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Saved: {out_path}")
print("Patch preview:")
print(patch)
