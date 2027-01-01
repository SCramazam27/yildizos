# RamOS

RamOS, Debian/Xfce tabanlı, Türkçe odaklı bir canlı masaüstü Linux dağıtımıdır.

## Özellikler

- RamOS 8.x canlı ISO ve diske kurulum
- Windows benzeri Başlat menüsü ve hızlı ayarlar
- Flathub doğrulanmış uygulama mağazası
- 17 dil çevirisi ve klavye desteği
- Wi-Fi, Bluetooth, tema, gece ışığı ve ekran görüntüsü araçları
- AppArmor, UFW, güncel güvenlik güncellemeleri ve Mac adresi gizleme

## Geliştirme

ISO üretimi `.github/workflows/yildizos.yml` iş akışıyla canlı sistemde yapılır. GitHub Actions'ta
**RamOS ISO** iş akışını elle başlatarak veya `main` dalındaki ISO iş akışı dosyasını değiştirerek
ISO oluşturulur.

Yerel araçlar `ramos/` altındadır. QEMU doğrulama betiği `tools/test7.py` dosyasındadır.

## Başlatma ve yayınlama

1. **RamOS ISO** iş akışıyla ISO ve SHA256 üretin.
2. **ISO testi** iş akışı otomatik olarak üretimi doğrular.
3. **Yayimla** iş akışında ISO'nun run ID'sini ve sürüm etiketi girin.

## Kontroller

ISO üretmeden önce temel Python, çeviri ve kabuk kontrollerini çalıştırın:

```sh
python3 tools/check_project.py
```
