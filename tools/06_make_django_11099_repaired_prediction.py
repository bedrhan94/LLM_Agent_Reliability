import json
import difflib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

out_path = (
    ROOT
    / "outputs"
    / "02_agent_predictions"
    / "pilot_debug"
    / "django__django-11099.repaired_v2.predictions.jsonl"
)

before = """import re

from django.core import validators
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class ASCIIUsernameValidator(validators.RegexValidator):
    regex = r'^[\\w.@+-]+$'
    message = _(
        'Enter a valid username. This value may contain only English letters, '
        'numbers, and @/./+/-/_ characters.'
    )
    flags = re.ASCII


@deconstructible
class UnicodeUsernameValidator(validators.RegexValidator):
    regex = r'^[\\w.@+-]+$'
    message = _(
        'Enter a valid username. This value may contain only letters, '
        'numbers, and @/./+/-/_ characters.'
    )
    flags = 0
"""

after = """import re

from django.core import validators
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class ASCIIUsernameValidator(validators.RegexValidator):
    regex = r'\\A[\\w.@+-]+\\Z'
    message = _(
        'Enter a valid username. This value may contain only English letters, '
        'numbers, and @/./+/-/_ characters.'
    )
    flags = re.ASCII


@deconstructible
class UnicodeUsernameValidator(validators.RegexValidator):
    regex = r'\\A[\\w.@+-]+\\Z'
    message = _(
        'Enter a valid username. This value may contain only letters, '
        'numbers, and @/./+/-/_ characters.'
    )
    flags = 0
"""

diff_body = "".join(
    difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile="a/django/contrib/auth/validators.py",
        tofile="b/django/contrib/auth/validators.py",
    )
)

patch = "diff --git a/django/contrib/auth/validators.py b/django/contrib/auth/validators.py\n" + diff_body

row = {
    "instance_id": "django__django-11099",
    "model_name_or_path": "manual_repaired_regex_anchor_v2",
    "model_patch": patch,
}

out_path.parent.mkdir(parents=True, exist_ok=True)

with out_path.open("w", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Saved: {out_path}")
print("Patch preview:")
print(patch)
