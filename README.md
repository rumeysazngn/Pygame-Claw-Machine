#  Pygame Pençe Makinesi Oyunu (Claw Machine Game)

Bu proje, popüler arcade oyunlarından esinlenilerek Python ve Pygame kütüphanesi kullanılarak geliştirilmiş, zaman sınırlandırmalı basit bir pençe makinesi simülasyonudur. Amacınız, pençe salınımını kontrol ederek mümkün olduğunca çok oyuncağı yakalamak ve ödül haznesine düşürmektir.

## ✨ Özellikler

* **Zaman Sınırlaması:** Oyuncuyu baskı altına almak için 60 saniyelik geri sayım sayacı.
* **Müzik ve Ses Efektleri:** Arka plan müziği, yakalama, düşürme ve kazanma sesleri ile zenginleştirilmiş oyun deneyimi (Tüm sesler mevcuttur).
* **Salınım Mekaniği:** Pençenin sürekli salınım yapması, oyunun zorluk seviyesini artırır.
* **Kazanma Şansı:** Gerçek bir pençe makinesine benzer şekilde, yakalama işlemi belirli bir olasılığa (`GRAB_SUCCESS_CHANCE = 0.8`) bağlıdır.

## ⚙️ Kurulum ve Çalıştırma

Oyunu yerel bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin.

### Önkoşullar

Bu projeyi çalıştırmak için Python'ın kurulu olması ve `pygame` kütüphanesine ihtiyacınız vardır.

```bash
# Pygame kütüphanesini yükleyin
pip install pygame

Pygame-Claw-Machine/
├── assets/
│   ├── background_music.ogg  # Arka plan müziği
│   ├── grab.wav              # Pençe sesi
│   ├── drop.wav              # Düşürme sesi
│   ├── win.wav               # Kazanma sesi
│   ├── claw.png              # Pençe görseli
│   ├── toy_bear.png          # Oyuncak görselleri
│   ├── toy_ball.png
│   ├── toy_duck.png
│   ├── toy_bunny.png
│   
└── main.py                   # Oyunun ana kodu



Kontrol,Açıklama
Sol Ok (←),Pençeyi sola hareket ettirir.
Sağ Ok (→),Pençeyi sağa hareket ettirir.
SPACE (Boşluk),Pençeyi aşağı indirir ve yakalama işlemini başlatır.
