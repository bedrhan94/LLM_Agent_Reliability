# Genel Açıklama

Bu çalışmada bizim amacımız, yapay zekâ tabanlı bir kod ajanının gerçek yazılım hatalarını ne kadar güvenilir şekilde düzeltebildiğini ölçmekti.

Bunun için gerçek açık kaynak projelerden alınmış hata örnekleriyle çalıştık. Modele bir hata açıklaması verildi ve modelden ilgili kodu inceleyip hatayı düzelten bir patch/yama üretmesi beklendi. Sonra bu yama otomatik test sistemiyle kontrol edildi. Testlerden geçerse başarılı, geçmezse başarısız kabul edildi.

Üç farklı yaklaşımı karşılaştırdık:

## A0 - Genel otonom ajan

Modeli neredeyse kendi haline bıraktık. Genel ajan gibi çalıştı. Temiz ölçebildiğimiz 10 örneklik alt kümede başarı 0/10 oldu. Çoğu durumda model ya hiç geçerli patch üretmedi ya da boş diff/no-tool-call döngüsüne girdi.

## A1 - İnsan promptlu tek deneme

Bu sefer modele daha düzgün ve yapılandırılmış bir prompt verdik. Yani "dosyayı bul, ilgili fonksiyonu oku, boş patch üretme, testleri düşün" gibi yönergeler verildi. Ama yine elle düzeltme yapılmadı. 50 örnek çalıştırıldı. Sonuç 1/50 başarı oldu.

A1 sonucunda:
- 37 örnekte hiç patch üretmedi.
- 11 örnekte patch üretti ama testleri geçemedi.
- 1 örnekte patch/eval hatası oldu.
- 1 örnek başarıyla çözüldü.

## A2 - Failure-guided repair pipeline

Burada bizim asıl önerdiğimiz yöntem kullanıldı. Model başarısız olunca başarısızlığın nedeni analiz edildi. Örneğin:
- Hiç patch üretmedi mi?
- Yanlış dosyaya mı baktı?
- Doğru dosyayı bulup eksik mi düzeltti?
- Testten neden kaldı?
- Patch uygulama hatası mı oldu?

Bu analizden sonra hedefli bir düzeltme yapıldı ve tekrar test edildi. Bu döngü sonunda 50 örneğin 50'si çözüldü.

## Ana sonuç

Sadece modeli çalıştırmak yeterli olmadı.  
Sadece iyi prompt vermek de yeterli olmadı.  
Başarıyı getiren şey, hatayı analiz edip kontrollü şekilde tekrar düzeltme yapan failure-guided repair döngüsü oldu.

Ana deney sonuçları:

| Koşul | Açıklama | Başarı |
|---|---|---|
| A0 | Genel otonom ajan | 0/10 |
| A1 | İnsan promptlu tek deneme | 1/50 |
| A2 | Failure-guided repair pipeline | 50/50 |

Bu çalışmada matematiksel/istatistiksel katkıya ihtiyaç duyduğumuz yer, bu farkların bilimsel olarak nasıl güçlü ifade edileceği ve deney sonuçlarının nasıl daha sağlam yorumlanacağıdır.
