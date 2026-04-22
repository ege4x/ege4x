# 🌌 Void Chat Tagger Bot

Gelişmiş, kaliteli ve emojili Telegram tagger botu. Kendi grubunuz için özel olarak tasarlandı.

## Özellikler

- 🌟 Gelişmiş emoji desteği
- 👑 Admin kontrolü
- 📊 Kullanıcı veritabanı
- ⚡ Asenkron işlemler
- 🎯 Grup üyelerini etiketleme
- 👥 Yönetici etiketleme
- 🎲 Rastgele etiketleme
- 👤 Özel kullanıcı etiketleme
- � Eğlenceli shipping özelliği
- �🔄 Çevrimiçi üye etiketleme (yakında)

## Kurulum

1. Python 3.8+ yüklü olduğundan emin olun
2. Gerekli paketleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

3. `.env` dosyası oluşturun ve BotFather'dan aldığınız token'ı ekleyin:
   ```bash
   cp .env.example .env
   ```

4. `.env` dosyasını düzenleyin:
   ```
   BOT_TOKEN=your_bot_token_here
   ADMIN_ID=your_telegram_user_id
   ```

5. Botu çalıştırın:
   ```bash
   python main.py
   ```

## Kullanım

Botu grubunuza ekleyin ve aşağıdaki komutları kullanın:

- `/start` - Bot hakkında bilgi
- `/help` - Yardım menüsü
- `/tag` - Tüm üyeleri etiketle
- `/tag 5` - 5 rastgele üyeyi etiketle
- `/tag random` - Rastgele bir üyeyi etiketle
- `/tag @username` - Özel üyeyi etiketle
- `/tag_admin` - Sadece yöneticileri etiketle
- `/ship` - Rastgele iki üyeyi ship et
- `/ship @user1 @user2` - Belirli iki üyeyi ship et
- `/tag_online` - Çevrimiçi üyeleri etiketle (yakında)

## Gereksinimler

- aiogram >= 3.7.0
- python-dotenv >= 1.0.1
- SQLAlchemy >= 2.0.30
- aiosqlite >= 0.20.0

## Lisans

Bu proje açık kaynak kodludur.