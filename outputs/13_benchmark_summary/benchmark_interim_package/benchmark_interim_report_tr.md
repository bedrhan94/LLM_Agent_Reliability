# LLM Agent Reliability - Ara Benchmark Analiz Raporu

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

