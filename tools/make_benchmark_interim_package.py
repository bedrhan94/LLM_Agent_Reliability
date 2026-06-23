# -*- coding: utf-8 -*-
import json
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import pandas as pd
import matplotlib.pyplot as plt


ROOT = Path(".")
OUT = ROOT / "outputs" / "13_benchmark_summary"
OUT.mkdir(parents=True, exist_ok=True)

comparison_path = OUT / "current_benchmark_comparison.csv"
assert comparison_path.exists(), f"Missing {comparison_path}"

df = pd.read_csv(comparison_path)

# Numeric score table
df_num = df.copy()
df_num["score_numeric"] = pd.to_numeric(df_num["score"], errors="coerce")

numeric_rows = df_num.dropna(subset=["score_numeric"]).copy()
numeric_rows.to_csv(OUT / "current_benchmark_comparison_numeric.csv", index=False, encoding="utf-8")

# 1) Overall benchmark scores
plot_df = numeric_rows.copy()
plot_df["label"] = plot_df["benchmark"] + "\n" + plot_df["model_or_method"]

plt.figure(figsize=(12, 6))
plt.bar(range(len(plot_df)), plot_df["score_numeric"])
plt.xticks(range(len(plot_df)), plot_df["label"], rotation=45, ha="right")
plt.ylim(0, 1.05)
plt.ylabel("Score")
plt.title("Current Benchmark Comparison: HumanEval, MBPP, SWE-bench Pilot")
plt.tight_layout()
plt.savefig(OUT / "fig_01_current_benchmark_scores.png", dpi=300)
plt.close()

# 2) HumanEval qwen3 adapter sensitivity
adapter = numeric_rows[
    (numeric_rows["benchmark"] == "HumanEval-20")
    & (numeric_rows["model_or_method"].str.contains("qwen3", case=False, na=False))
].copy()

plt.figure(figsize=(8, 5))
plt.bar(adapter["model_or_method"], adapter["score_numeric"])
plt.xticks(rotation=30, ha="right")
plt.ylim(0, 1.05)
plt.ylabel("pass@1")
plt.title("qwen3:8b HumanEval-20 Adapter Sensitivity")
plt.tight_layout()
plt.savefig(OUT / "fig_02_qwen3_adapter_sensitivity.png", dpi=300)
plt.close()

# 3) Best function-level/problem-level model comparison
model_comp = pd.DataFrame([
    {"benchmark": "HumanEval-20", "model": "qwen3:8b best observed", "score": 0.85},
    {"benchmark": "HumanEval-20", "model": "qwen2.5-coder:7b", "score": 0.90},
    {"benchmark": "MBPP-20", "model": "qwen3:8b", "score": 0.80},
    {"benchmark": "MBPP-20", "model": "qwen2.5-coder:7b", "score": 0.85},
])
model_comp.to_csv(OUT / "function_level_model_comparison.csv", index=False, encoding="utf-8")

plt.figure(figsize=(9, 5))
labels = model_comp["benchmark"] + "\n" + model_comp["model"]
plt.bar(range(len(model_comp)), model_comp["score"])
plt.xticks(range(len(model_comp)), labels, rotation=30, ha="right")
plt.ylim(0, 1.05)
plt.ylabel("pass@1")
plt.title("Function-Level and Problem-Level Coding Baselines")
plt.tight_layout()
plt.savefig(OUT / "fig_03_function_level_model_comparison.png", dpi=300)
plt.close()

# 4) Coding vs repo-level repair framing
framing = pd.DataFrame([
    {"category": "HumanEval-20\nqwen2.5-coder", "score": 0.90, "type": "function-level coding"},
    {"category": "MBPP-20\nqwen2.5-coder", "score": 0.85, "type": "problem-level coding"},
    {"category": "SWE-bench-20\ntargeted/manual", "score": 1.00, "type": "repository-level repair after targeted/manual intervention"},
])
framing.to_csv(OUT / "coding_vs_repair_framing.csv", index=False, encoding="utf-8")

plt.figure(figsize=(8, 5))
plt.bar(framing["category"], framing["score"])
plt.ylim(0, 1.05)
plt.ylabel("Observed score")
plt.title("Coding Benchmarks vs Repository-Level Repair Evidence")
plt.tight_layout()
plt.savefig(OUT / "fig_04_coding_vs_repair_framing.png", dpi=300)
plt.close()

# Turkish interim report
report = f"""# LLM Agent Reliability - Ara Benchmark Analiz Raporu

## Genel Durum

Bu ara rapor, şu ana kadar tamamlanan üç deney hattını birleştirir:

1. SWE-bench Lite 20 instance pilot repair çalışması
2. HumanEval-20 mini function-level coding baseline
3. MBPP-20 mini problem-level coding baseline

## SWE-bench Pilot

SWE-bench Lite pilot çalışmasında 20 instance değerlendirme hattına alınmıştır.
Targeted/manual repair süreci sonunda 20/20 instance resolved olarak kapanmıştır.
Bu sonuç, modelin doğrudan general-agent başarısını değil, hedefli onarım sürecinin kapatılmış pilot çıktısını temsil eder.

## HumanEval-20 Sonuçları

HumanEval-20 tarafında qwen3:8b için adapter duyarlılığı gözlenmiştir:

- v1 simple adapter: pass@1 = 0.85
- v3 compile-checked adapter: pass@1 = 0.70
- v4 normalized adapter: pass@1 = 0.35

qwen2.5-coder:7b aynı 20 görev üzerinde pass@1 = 0.90 elde etmiştir.

Bu bulgu, function-level kod üretim başarısının yalnızca model kapasitesine değil, output adapter, prompt ve post-process tasarımına da duyarlı olduğunu gösterir.

## MBPP-20 Sonuçları

MBPP-20 tarafında:

- qwen3:8b: pass@1 = 0.80
- qwen2.5-coder:7b: pass@1 = 0.85

Bu sonuç, iki lokal modelin problem-level kod üretiminde güçlü olduğunu; qwen2.5-coder:7b modelinin HumanEval ve MBPP mini baseline üzerinde daha stabil göründüğünü göstermektedir.

## Ana Akademik Yorum

HumanEval ve MBPP sonuçları, lokal modellerin temel kod üretim kapasitesinin makul seviyede olduğunu göstermektedir.
Buna karşın SWE-bench pilotunda qwen3:8b general-agent koşumlarında no-tool-call, empty-diff loop, shallow inspection, wrong version assumption ve hidden-test mismatch gibi hatalar gözlenmiştir.

Bu nedenle ana çıkarım şudur:

> Function-level code generation performance and repository-level software repair reliability are not the same capability.

Model basit fonksiyon veya bağımsız problem çözebiliyor olabilir; ancak gerçek repository-level repair süreci dosya bulma, bağlam anlama, patch üretme, test beklentisini yakalama ve hidden-test uyumu gibi ek güvenilirlik katmanları gerektirir.

## Mevcut Tablo Özeti

- HumanEval-20 en iyi mini sonuç: qwen2.5-coder:7b, pass@1 = 0.90
- MBPP-20 en iyi mini sonuç: qwen2.5-coder:7b, pass@1 = 0.85
- SWE-bench pilot targeted/manual repair: resolved rate = 1.00
- qwen3:8b HumanEval adapter aralığı: 0.35–0.85

## Sonraki Adım

Sıradaki deney hattı E3'tür:

- SWE-bench Lite genişletme
- 20 instance pilot setten 50 instance seviyesine geçiş
- Her yeni instance için:
  - general-agent outcome
  - failure taxonomy
  - final repair status
  - RS-v2 score
  - local/hidden mismatch durumu

"""

(OUT / "benchmark_interim_report_tr.md").write_text(report, encoding="utf-8")

# Package selected files
package_dir = OUT / "benchmark_interim_package"
if package_dir.exists():
    shutil.rmtree(package_dir)
package_dir.mkdir(parents=True, exist_ok=True)

files_to_copy = [
    OUT / "current_benchmark_comparison.csv",
    OUT / "current_benchmark_comparison_numeric.csv",
    OUT / "function_level_model_comparison.csv",
    OUT / "coding_vs_repair_framing.csv",
    OUT / "benchmark_interim_report_tr.md",
    OUT / "fig_01_current_benchmark_scores.png",
    OUT / "fig_02_qwen3_adapter_sensitivity.png",
    OUT / "fig_03_function_level_model_comparison.png",
    OUT / "fig_04_coding_vs_repair_framing.png",
]

for p in files_to_copy:
    if p.exists():
        shutil.copy2(p, package_dir / p.name)

# Include lock zip references if available
lock_candidates = [
    ROOT / "outputs" / "final_pilot_lock.zip",
    ROOT / "outputs" / "10_humaneval" / "final_humaneval_20_lock.zip",
    ROOT / "outputs" / "11_mbpp" / "final_mbpp_20_lock.zip",
]

for p in lock_candidates:
    if p.exists():
        shutil.copy2(p, package_dir / p.name)

zip_path = OUT / "benchmark_interim_package.zip"
if zip_path.exists():
    zip_path.unlink()

with ZipFile(zip_path, "w", ZIP_DEFLATED) as z:
    for p in package_dir.rglob("*"):
        if p.is_file():
            z.write(p, p.relative_to(package_dir.parent))

print("CREATED_PACKAGE:", zip_path)
print("PACKAGE_SIZE_BYTES:", zip_path.stat().st_size)

print("\nFILES:")
for p in sorted(package_dir.iterdir()):
    print("-", p.name)

print("\nSUMMARY TABLE:")
print(pd.read_csv(OUT / "current_benchmark_comparison.csv").to_string(index=False))
