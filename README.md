# yildizos

RamOS 9.0 canlı ve kurulabilir ISO üretir. Arayüz düzenlemeleri içermez;
yeni özellikler komut satırı araçları ve açılış optimizasyonlarıdır.

## Komut satırı araçları

```sh
# Ev dizinini harici bir dizine yedekle (SHA-256 dosyasıyla birlikte)
ramos-arac yedekle /media/kullanici/yedek

# Belirli bir dizini yedekle; istenirse gzip sıkıştırma uygula
ramos-arac yedekle /media/kullanici/yedek --kaynak /home/kullanici --gzip

# Arşivi hedef ev dizinine geri yükle
ramos-arac geri-yukle /media/kullanici/yedek/ramos-yedek-....tar

# Sistem, açılış ve başarısız birim bilgileri
ramos-arac tani
ramos-arac tani --json
```

Yedekler önbellek dizinlerini atlar ve özel dosyaları arşivlemez. Geri
yüklemede SHA-256 denetimi, yol traversal ve sembolik bağlantı güvenlik
kontrolleri uygulanır.

## Test

```sh
python3 tools/test_arac.py
```
