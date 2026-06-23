"""
Projenin tamamını anlatan Türkçe özet Word belgesi oluşturur.
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = Path("outputs/20_q1_manuscript/PROJE_OZET_HERSEY.docx")

doc = Document()

# ---- sayfa kenarları ----
for sec in doc.sections:
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    sec.left_margin = Inches(1.25)
    sec.right_margin = Inches(1.25)

def H1(text):
    p = doc.add_heading(text, level=1)
    p.runs[0].font.size = Pt(15)
    p.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    return p

def H2(text):
    p = doc.add_heading(text, level=2)
    p.runs[0].font.size = Pt(13)
    p.runs[0].font.color.rgb = RGBColor(0x2E, 0x74, 0xB5)
    return p

def H3(text):
    p = doc.add_heading(text, level=3)
    p.runs[0].font.size = Pt(12)
    return p

def body(text, bold_first=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    if bold_first:
        r = p.add_run(bold_first + " ")
        r.bold = True
    p.add_run(text)
    return p

def bullet(text, bold_part=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    if bold_part:
        r = p.add_run(bold_part + " ")
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p

def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("💡 " + text)
    run.italic = True
    run.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    return p

def add_table(headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    hrow = t.rows[0]
    for i, h in enumerate(headers):
        cell = hrow.cells[i]
        cell.text = h
        for run in cell.paragraphs[0].runs:
            run.bold = True
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri+1].cells[ci].text = val
    doc.add_paragraph()

# ================================================================
# KAPAK
# ================================================================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("RAPS PROJESİ — TAMAMI")
r.bold = True
r.font.size = Pt(20)
r.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

doc.add_paragraph()
p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = p2.add_run("Ne yaptık? Neden yaptık? Nasıl yaptık? Sonuçlar neler?")
r2.italic = True
r2.font.size = Pt(13)

doc.add_paragraph()
p3 = doc.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
p3.add_run("Hazırlayan: Claude Code + Sen\nTarih: Haziran 2026").font.size = Pt(11)
doc.add_page_break()

# ================================================================
# 1. PROJENİN AMACI
# ================================================================
H1("1. Projenin Amacı — Neden Bunu Yaptık?")

body(
    "Bu projenin tek sorusu şu: "
    '"LLM (büyük dil modeli) tabanlı yazılım onarım ajanları ne kadar güvenilir?" '
    "Bu soruyu sormak için SWE-bench Lite adlı gerçek dünya yazılım hata testlerini kullandık. "
    "SWE-bench, GitHub'dan alınmış gerçek hata raporlarından oluşuyor. Her görevde "
    "modele 'şu hata var, düzelt' deniyor ve model bir kod yaması (patch) üretiyor. "
    "Bu yama gerçekten hatayı çözüyor mu? Docker container içinde test edilerek anlaşılıyor."
)

body(
    "Nihai hedef: Bu araştırmayı bir Q1 akademik dergiye makale olarak göndermek. "
    "Q1 dergi = Scopus'ta üst çeyrek, yani alanının en saygın dergilerinden biri."
)

note(
    "Tek sayı (çözüm oranı) yetmez diyoruz. Modelin mi çözdü, insan mı yardım etti, "
    "nereden nasıl çözdü — bunları da açıklamamız gerekiyor. İşte bu 'provenance-aware' "
    "(köken farkındalıklı) dediğimiz yaklaşımın özü."
)

doc.add_paragraph()

# ================================================================
# 2. SWE-BENCH NEDİR
# ================================================================
H1("2. SWE-bench Nedir? Altyapı Nasıl Çalışıyor?")

body(
    "SWE-bench Princeton Üniversitesi tarafından geliştirilmiş bir benchmark. "
    "Her 'instance' (görev) şunları içeriyor:"
)
bullet("Gerçek bir GitHub deposu (Django, matplotlib, scikit-learn vb.)")
bullet("Gerçek bir hata raporu / issue açıklaması")
bullet("O hatayı test eden gerçek test dosyaları")
bullet("Modelin patch'i doğru mu? → Docker container içinde otomatik test")

body(
    "SWE-bench Lite = 300 görevden oluşan versiyon, biz bunun 50'sini hedef aldık. "
    "Değerlendirme süreci: "
    "Model bir git diff (kod değişikliği) üretiyor → harness bunu uyguluyor → testleri koşuyor. "
    "FAIL→PASS: 'Çözüldü!' PASS→FAIL: 'Bozdu!' İkisi de geçerse = RESOLVED."
)

note(
    "Docker: Her instance izole bir sanal ortamda çalışıyor. Bu sayede model bir instance'da "
    "başka şeylere dokunamıyor ve sonuçlar tekrar üretilebilir (reproducible)."
)

doc.add_paragraph()

# ================================================================
# 3. DENEY TASARIMI
# ================================================================
H1("3. Deneyin Tasarımı — 4 Koşul")

body(
    "Projeyi 4 ayrı 'koşul' (condition) üzerine kurduk. Her koşul farklı bir soru soruyor:"
)

add_table(
    ["Koşul", "Model / Yöntem", "Kaç Instance", "Ne Test Ediyor?"],
    [
        ["A0", "qwen3:8b — serbest bırak", "10", "Model prompt olmadan ne yapıyor?"],
        ["A1", "qwen3:8b — özenle yazılmış prompt", "50", "İyi prompt ne kadar fark yaratır?"],
        ["A1b (YENİ)", "qwen2.5-coder:7b — aynı prompt", "50", "Kod özelleşmesi fark eder mi?"],
        ["A2", "İnsan + model birlikte (HITL)", "50", "İnsan yardımıyla maksimum ne mümkün?"],
    ]
)

H2("A0 — Otonom Temel Çizgi")
body(
    "qwen3:8b modeline sadece 'hata var, düzelt' dedik. Prompt mühendisliği yok. "
    "10 instance üzerinde test ettik. Sonuç: 0/10 çözdü, 2 tane yama (patch) üretti. "
    "Bu bize 'bare minimum' nedir onu gösterdi."
)

H2("A1 — İnsan Mühendisliği ile Tek-Atış Prompting")
body(
    "Aynı model (qwen3:8b) ama bu sefer çok dikkatli yazılmış bir sistem promptu ile. "
    "Prompt 3 versiyonda geliştirildi (v1 → v2 → v3). v3'te modele şunlar söyleniyor:"
)
bullet("Önce ilgili dosyayı sed -n ile aç, sonra karar ver")
bullet("git diff'i boşsa bitmedi demektir, düzenleme yapmaya devam et")
bullet("Test dosyalarına dokunma")
bullet("En küçük değişikliği yap")

body("Sonuç: 50 instance'ta 1 tane çözdü (django__django-10914), 13 tane yama üretti.")
note(
    "Çözdüğü tek instance: FILE_UPLOAD_PERMISSIONS'ı 0o644 yapan tek satırlık değişiklik. "
    "En basit türden bir düzeltme — iyi prompt bile yeterli olmadı diğerlerinde."
)

H2("A2 — İnsan-Döngülü Onarım (HITL)")
body(
    "Burada bir model + insan birlikte çalışıyor. Süreç şöyle: "
    "Hata çıktısını gör → depoyu incele → patch yaz → test et → olmadıysa tekrar dene. "
    "50/50 instance çözüldü. Ama bu 'model tek başına çözdü' demek değil! "
    "Bu yüzden makalede bunu açıkça 'human-in-the-loop repair' olarak etiketledik."
)
body(
    "A2 sonuçları iki kanıt bloğuna ayrıldı:"
)
bullet("pilot20: İlk 20 instance — değerlendirme raporu var, patch dosyası tam yok")
bullet("expanded30: Sonraki 30 instance (E3 batch) — patch dosyası + değerlendirme raporu var")

doc.add_paragraph()

# ================================================================
# 4. YENİ MODEL EKLEMESİ
# ================================================================
H1("4. Neden İkinci Model Ekledik? (A1b — qwen2.5-coder:7b)")

H2("Karar Süreci")
body(
    "Makaleyi daha güçlü yapmak için 'model karşılaştırması' eklemek istedik. "
    "Hipotez: Kod konusunda özelleşmiş bir model, genel amaçlı modelden daha iyi olmalı. "
    "Bu çok mantıklı bir varsayım — ama test etmedikçe kanıtlanamaz."
)

body("İlk plan OpenRouter üzerinden DeepSeek V3 kullanmaktı. Ama:")
bullet("OpenRouter hesabında kredi yoktu → API 402 hatası")
bullet("Tüm ücretsiz modeller de devre dışıydı")
bullet("Çözüm: Yerel Ollama'da zaten kurulu olan qwen2.5-coder:7b'yi kullandık")

note(
    "qwen2.5-coder:7b: Qwen ailesi içinde kod üretimine odaklanmış model. "
    "~7B parametre — qwen3:8b ile neredeyse aynı boyut. Alibaba Cloud tarafından geliştirildi. "
    "HumanEval, MBPP gibi kod benchmark'larında genel modelden daha iyi çıkıyor."
)

H2("Teknik Engel: Tool Call Sorunu")
body(
    "qwen2.5-coder:7b'de ciddi bir teknik sorunla karşılaştık. qwen3:8b, "
    "OpenAI formatında 'tool call' yapıyor (JSON ile komut seçiyor). "
    "qwen2.5-coder:7b ise bunu desteklemiyor — düz metin yazıyor."
)
body("Çözüm: mini-swe-agent'ın 'litellm_textbased' modunu kullandık:")
bullet("Model, her bash komutunu özel bir blok içine yazıyor: ```mswea_bash_command")
bullet("Sistem bu bloğu regex ile parse edip komutu çalıştırıyor")
bullet("Prompt güncellendi: 'Her yanıtta tam olarak bir mswea_bash_command bloğu olmalı'")

body(
    "Bu çözümün işe yarayıp yaramadığını nasıl anladık? "
    "Trajectory loglarında modelin sürekli mswea_bash_command blokları yazdığını gördük. "
    "Sistem bunları düzgün okuyup çalıştırdı — format sorunu yoktu."
)

doc.add_paragraph()

# ================================================================
# 5. ÇALIŞMANIN KOŞTURULMASI
# ================================================================
H1("5. Deneyi Nasıl Koşturduk?")

H2("Altyapı")
bullet("Ollama: Yerel sunucu (localhost:11434) üzerinde modeller çalışıyor")
bullet("mini-swe-agent v2.2.8: Ajan döngüsünü yöneten framework")
bullet("SWE-bench harness: Docker içinde patch değerlendirme")
bullet("900 saniye: Her instance için maksimum süre (timeout)")

H2("A1b için 50 Instance Sırası")
body("Her instance için otomatik süreç şöyle işledi:")
bullet("1. Docker container başlat (ilgili repo kurulu)")
bullet("2. Modeli çalıştır — 900 saniye süre ver")
bullet("3. Log/trajectory dosyasından git patch çıkar")
bullet("4. SWE-bench harness ile patch'i değerlendir")
bullet("5. Sonucu kaydet (resolved / unresolved / no_patch / timeout)")

body(
    "50 instance toplamda birkaç saatte tamamlandı. "
    "Her instance ortalama ~15–18 dakika sürdü (900 saniye timeout)."
)

H2("Çıkan Sonuçlar")
add_table(
    ["Durum", "Instance Sayısı", "Açıklama"],
    [
        ["Timeout (900s)", "50/50", "Tüm instancelar zaman aşımına uğradı"],
        ["Patch üretildi", "2/50", "Sadece 2 instance kod değişikliği üretti"],
        ["RESOLVED", "0/50", "Hiçbiri çözülemedi"],
        ["Patch Eval Error", "1/50", "1 instanceda değerlendirme hatası"],
    ]
)

note(
    "Model çalışmıyor değildi! Step count 120-150'ye ulaşıyordu. "
    "Sürekli grep, find, sed -n ile dosyaları okuyordu ama hiç düzenleme yapmıyordu. "
    "Buna 'analysis paralysis' (analiz felci) dedik."
)

doc.add_paragraph()

# ================================================================
# 6. BULGULAR KARŞILAŞTIRMASI
# ================================================================
H1("6. 4 Koşulun Karşılaştırması — Ne Öğrendik?")

add_table(
    ["Koşul", "Model", "Çözüm", "Üretilen Patch", "Timeout Oranı"],
    [
        ["A0 (otonom)", "qwen3:8b", "0/10 (%0)", "2 (%20)", "Kısmi"],
        ["A1 (genel prompt)", "qwen3:8b", "1/50 (%2)", "13 (%26)", "Kısmi"],
        ["A1b (kod modeli)", "qwen2.5-coder:7b", "0/50 (%0)", "2 (%4)", "50/50 (%100)"],
        ["A2 (insan+model)", "Human-in-the-loop", "50/50 (%100)", "50 (%100)", "—"],
    ]
)

H2("Ana Bulgular")

body("", bold_first="Bulgu 1:")
body(
    "Tek-atış prompting güvenilir değil. "
    "Ne kadar iyi prompt yazarsan yaz, 7-8B modeller 50 instance'ta sadece 1-2 tane çözüyor."
)

body("", bold_first="Bulgu 2 (Sürpriz!):")
body(
    "Kod modeli genel modelden DAHA KÖTÜ çıktı! "
    "qwen3:8b %26 patch üretirken, qwen2.5-coder:7b sadece %4 patch üretti. "
    "Tüm instancelar timeout oldu. Bu hipotezimizle tamamen zıt bir sonuç."
)

body("", bold_first="Bulgu 3:")
body(
    "İnsan yardımıyla (A2) 50/50 çözüldü. Ama bu modelin başarısı değil — "
    "hata çıktısını görerek, hedefli müdahaleyle, iteratif test ederek ulaşıldı."
)

body("", bold_first="Neden kod modeli daha kötü?")
body(
    "Üç olası açıklama: "
    "(1) Kod eğitimi modeli çok temkinli yapıyor — okur ama dokunmaz. "
    "(2) Prompt qwen3:8b için optimize edilmişti, kod modeli için değil. "
    "(3) 7-8B ölçeğinde kod özelleşmesi repository-level görevlerde avantaj sağlamıyor."
)

doc.add_paragraph()

# ================================================================
# 7. FAILURE MODLARI
# ================================================================
H1("7. Neden Başarısız Oldular? Failure Mode Analizi")

H2("A1 (qwen3:8b) Failure Mode'ları")
add_table(
    ["Failure Modu", "Instance Sayısı", "Açıklama"],
    [
        ["Empty-diff döngüsü", "~22/37", "Model git diff koşuyor, boş görüyor, düzenleme yapmıyor, tekrarlıyor"],
        ["Yanlış dosya düzenledi", "~8/37", "Test dosyası / doküman değiştirdi, kaynak kod değişmedi"],
        ["Context tükenmesi", "~7/37", "Çok fazla dosya gezdi, mantığı bozuldu, patch üretemedi"],
        ["Patch üretildi ama yanlış", "11/50", "Doğru dosyayı buldu ama mantık hatası yaptı"],
    ]
)

H2("A1b (qwen2.5-coder:7b) Failure Mode'ları")
body(
    "Hemen hepsinde tek bir failure mode var: Analysis Paralysis (Analiz Felci)."
)
body(
    "Model şunu yapıyor: grep ile dosyayı buluyor → sed -n ile içeriğe bakıyor → "
    "alternatif dosyalara bakıyor → geri dönüyor → tekrar bakıyor → timeout. "
    "Hiç sed -i (düzenleme) veya Python yazma komutu görmüyoruz. "
    "Adım sayısı 120-150'ye ulaşıyor ama hepsi read-only komutlar."
)
note(
    "Bu çok önemli bir bulgu: Kod modeli 'anlamak' konusunda iyiydi ama 'hareket etmek' "
    "konusunda çok temkindi. Belki eğitim verisi 'iyi kod yaz, yanlış yapma' diyordu — "
    "bu da modeli düzenleme yapmaktan alıkoydu."
)

doc.add_paragraph()

# ================================================================
# 8. YAZILAN MAKALE
# ================================================================
H1("8. Makale — Ne Yazdık?")

H2("Makale Başlığı")
body(
    '"Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents"'
)
body(
    "Türkçesi: LLM Yazılım Onarım Ajanlarının Köken ve Eser Farkındalıklı Güvenilirlik Değerlendirmesi"
)

H2("Makale Yapısı")
add_table(
    ["Bölüm", "Ne Anlatıyor?", "Kelime ~"],
    [
        ["Abstract", "Projenin özeti, 4 koşul, ana bulgular", "350"],
        ["1. Introduction", "Neden tek sayı (resolved rate) yetmiyor? 4 ana bulgu", "900"],
        ["2. Related Work", "SWE-bench, LLM ajanlar, kod modelleri, HITL onarım", "700"],
        ["3. Methodology", "4 koşulun detaylı tanımı, altyapı, metrikler", "1000"],
        ["4. Results", "Tablolar, failure mode analizi, istatistik testleri", "1100"],
        ["5. Discussion", "Kod modeli neden başarısız? Tasarım önerileri, sınırlılıklar", "2500"],
        ["6. Conclusion", "Özet bulgular, gelecek çalışma", "400"],
        ["References", "9 akademik kaynak", "200"],
    ]
)

body(
    "Toplam: ~7848 kelime. Hedef Q1 dergi için gereken ~7500-8000 kelime aralığında."
)

H2("Makalenin Ana Katkısı")
body(
    "Sadece 'ne kadar çözdü?' değil, şunları da raporla:"
)
bullet("Patch üretildi mi? (patch-produced count)")
bullet("Neden başarısız oldu? (failure mode distribution)")
bullet("Timeout oldu mu? (timeout rate)")
bullet("Kim yaptı? (patch provenance — model mi, insan mı?)")
bullet("Maliyet ne kadar? (insan zamanı, token kullanımı)")

note(
    "Bu framework sayesinde A1 vs A1b karşılaştırmasında %2 vs %0 çözüm oranından "
    "çok daha önemli bir şey görüyoruz: %26 patch üretimi vs %4 patch üretimi, "
    "ve tamamen farklı failure mode'lar. Bu bilgi sadece resolved rate'e bakınca kaybolurdu."
)

H2("Üretilen Dosyalar")
bullet("full_manuscript_draft_v12_multimodel.md — kaynak markdown metin")
bullet("LLM_Agent_Reliability_Q1_Manuscript_Draft_v12_Multimodel.docx — Word belgesi")
bullet("Gap audit: 20/20 kriter PASS")

doc.add_paragraph()

# ================================================================
# 9. DOSYA VE ARAÇLAR
# ================================================================
H1("9. Oluşturulan Araçlar ve Dosyalar")

H2("Konfigürasyon Dosyaları")
bullet(
    "configs/mini_swebench_ollama_qwen25coder_7b_human_prompt_v3.yaml",
    bold_part="A1b config:"
)
body(
    "  qwen2.5-coder:7b için YAML config. Kritik ekleme: model_class: litellm_textbased. "
    "  Bu olmadan model 'tool call' hatası veriyordu."
)

H2("Çalıştırma Araçları")
bullet("tools/run_qwen25coder_one.sh — Tek instance çalıştırır")
bullet("tools/run_qwen25coder_50.sh — 50 instance'ı batch olarak çalıştırır, kaldığı yerden devam eder")
bullet("tools/eval_qwen25coder_one.sh — Bir instance için SWE-bench değerlendirmesi")
bullet("tools/extract_qwen25coder_prediction.py — Log/traj'dan git patch çıkarır")
bullet("tools/summarize_qwen25coder.py — Tüm sonuçları CSV/MD olarak özetler")

H2("Sonuç Tabloları")
bullet(
    "outputs/16_q1_multimodel_runs/qwen25coder_7b/tables/qwen25coder_7b_results_summary.md",
    bold_part="A1b özet:"
)
bullet(
    "outputs/19_q1_final_tables/table_12_manuscript_main_a0_a1_a2_results.csv",
    bold_part="4 koşul tablosu:"
)

doc.add_paragraph()

# ================================================================
# 10. SONRAKI ADIMLAR
# ================================================================
H1("10. Sıradaki Adımlar")

H2("Dergi Seçimi")
add_table(
    ["Dergi", "Q", "Öneri Sırasına", "Tahmini Kabul"],
    [
        ["Empirical Software Engineering (EMSE)", "Q1", "1. tercih", "%35-40"],
        ["ACM TOSEM", "Q1", "2. tercih", "%25-35"],
        ["Journal of Systems & Software (JSS)", "Q1", "3. tercih (hızlı)", "%40-50"],
        ["IEEE TSE", "Q1", "Prestij / uzun vade", "%15-20"],
    ]
)

H2("Dergi Seçilince Yapılacaklar")
bullet("Abstract → seçilen derginin scope diline göre ufak ayarlamalar")
bullet("Makaleyi o derginin template'ına (LaTeX/Word) dönüştürme")
bullet("Cover letter yazma")
bullet("Artifact paketi hazırlama (GitHub/Zenodo'ya yükleme)")
bullet("Submission")

doc.add_paragraph()

# ================================================================
# ÖZET
# ================================================================
H1("Özet — Her Şey Bir Arada")

body(
    "Bu projeyi şöyle özetleyebiliriz: "
    "LLM ajanlarının yazılım hatalarını ne kadar güvenilir düzeltebildiğini ölçtük. "
    "Sadece 'çözdü mü?' değil, 'nasıl çözdü, neden başaramadı, kimin yardımıyla çözdü?' "
    "sorularını da cevapladık."
)
body(
    "İki model karşılaştırdık: genel amaçlı qwen3:8b vs kod özelleşmeli qwen2.5-coder:7b. "
    "Şaşırtıcı sonuç: kod modeli daha kötü çıktı. Çünkü çok temkinli davranıp "
    "dosyaları okuyup durdu, hiç düzenleme yapmadı."
)
body(
    "İnsan yardımıyla (A2) 50/50 çözüldü ama bu modelin başarısı değil — "
    "hata bilgisiyle yönlendirilen hedefli müdahalenin başarısı."
)
body(
    "Bu bulguların tümünü ~7848 kelimelik bir Q1 makalesine dönüştürdük. "
    "Dergi seçilince submission hazır."
)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"Saved: {OUT}")
