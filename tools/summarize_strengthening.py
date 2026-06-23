"""Summarize results for all three strengthening conditions."""
import json, glob
from pathlib import Path
import pandas as pd

CONDITIONS = {
    "a1_run2":     "qwen3_8b_human_prompt_v3_run2",
    "a1b_run2":    "qwen25coder_7b_human_prompt_v3_run2",
    "a1c_control": "qwen3_8b_textbased_human_prompt_v3",
}

BASE = Path("outputs/22_q1_strengthening")
TABLE_DIR = BASE / "summary"
TABLE_DIR.mkdir(parents=True, exist_ok=True)

rows = []

for condition, model_tag in CONDITIONS.items():
    meta_dir = BASE / condition / "runs" / "meta"
    report_base = BASE / condition / "reports"

    analysis_files = sorted(meta_dir.glob(f"*.{model_tag}.analysis.json"))
    n_total = len(analysis_files)

    n_patch = 0; n_resolved = 0; n_timeout = 0; n_complete = 0

    for af in analysis_files:
        a = json.loads(af.read_text())
        if a.get("has_patch"): n_patch += 1
        if a.get("interrupted"): n_timeout += 1
        if a.get("has_complete_marker"): n_complete += 1

        instance_id = a.get("instance_id", "")
        safe_id = instance_id.replace("/", "_").replace(":", "_")
        report_dirs = list(report_base.glob(f"{safe_id}"))
        for rd in report_dirs:
            report_files = list(rd.glob("*.json"))
            for rf in report_files:
                try:
                    r = json.loads(rf.read_text())
                    if r.get("resolved"): n_resolved += 1
                except Exception:
                    pass

    rows.append({
        "condition": condition,
        "model_tag": model_tag,
        "n_total": n_total,
        "n_patch": n_patch,
        "patch_pct": round(100*n_patch/max(n_total,1), 1),
        "n_resolved": n_resolved,
        "resolved_pct": round(100*n_resolved/max(n_total,1), 1),
        "n_timeout": n_timeout,
        "timeout_pct": round(100*n_timeout/max(n_total,1), 1),
        "n_complete": n_complete,
    })

df = pd.DataFrame(rows)
print(df.to_string(index=False))

csv_path = TABLE_DIR / "strengthening_results.csv"
df.to_csv(csv_path, index=False)
print(f"\nSaved: {csv_path}")

# Also write markdown
md_lines = ["# Strengthening Conditions — Results Summary", ""]
md_lines.append(df.to_markdown(index=False))
md_lines += ["", "## Interpretation", "",
    "| Comparison | What it tells us |",
    "|---|---|",
    "| A1 vs A1-run2 | Variance across runs (same model, same interface) |",
    "| A1b vs A1b-run2 | Variance across runs (code model, textbased) |",
    "| A1c-control vs A1b | Model effect (qwen3 vs qwen2.5-coder, same textbased interface) |",
    "| A1c-control vs A1 | Interface effect (textbased vs tool-calling, same qwen3 model) |",
    "",
    "If A1c ≈ A1b (analysis paralysis): interface is the primary cause of the behavioral difference.",
    "If A1c ≈ A1 (patch attempts): model type is the primary cause.",
]
md_path = TABLE_DIR / "strengthening_results.md"
md_path.write_text("\n".join(md_lines))
print(f"Saved: {md_path}")
