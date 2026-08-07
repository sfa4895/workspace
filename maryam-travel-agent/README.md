# Maryam Travel — Raqobatchilar tahlili agenti

Telegram'dagi raqobatchi tur firmalarining public kanallarini doimiy kuzatib, yangi postlarni AI yordamida tahlil qiluvchi va Maryam Travel uchun biznes xulosalar chiqaruvchi AI-agent.

## Imkoniyatlar

- **Avtomatik monitoring** — raqobatchi kanallardagi har bir yangi postni olish
- **Post yuborish** — har bir yangi post Maryam Travel jamoasiga Telegram orqali yuboriladi
- **AI tahlil** — postdan davlat, shahar, mehmonxona, sana, narx, valyuta, aviachipta, aksiya ajratish (Google Gemini)
- **Solishtirish** — bir xil/o'xshash turlarni raqobatchilar o'rtasida solishtirish
- **Eng arzon** — qaysi tur kimda eng arzonligini aniqlash
- **Narx kuzatuvi** — narxlarning oshishi/pasayishini kuzatish (5%+ o'zgarishda ogohlantirish)
- **Yangi yo'nalishlar** — yangi yo'nalish va aksiyalarni aniqlash
- **Analitika** — eng faol raqobatchilar va eng ko'p taklif qilinayotgan yo'nalishlar
- **Hisobotlar** — kunlik va haftalik qisqa AI analitik xulosa
- **Dashboard** — veb-interfeys orqali real-time ko'rish
- **Bot orqali kanal boshqaruvi** — `/qoshish`, `/ochirish`, `/kanallar` buyruqlari

## Arxitektura

```
maryam-travel-agent/
├── app/
│   ├── main.py              # FastAPI + Dashboard
│   ├── config.py            # Sozlamalar
│   ├── db.py                # Ma'lumotlar bazasi
│   ├── api/routes.py        # REST API
│   ├── models/database.py   # SQLAlchemy modellari
│   └── services/
│       ├── telegram_monitor.py  # Kanal kuzatuvi (Telethon)
│       ├── ai_parser.py         # AI post tahlili (Google Gemini)
│       ├── analytics.py         # Post qayta ishlash + solishtirish
│       ├── reporting.py         # Analitika va hisobotlar
│       ├── notifier.py          # Telegram bildirishnomalar
│       ├── telegram_bot.py      # Bot orqali kanal boshqaruvi
│       ├── channel_manager.py   # Kanal CRUD logikasi
│       └── scheduler.py         # Kunlik/haftalik hisobotlar
├── run.py                   # Ishga tushirish
├── docker-compose.yml
└── requirements.txt
```

## O'rnatish

### 1. Telegram API kalitlari

1. [my.telegram.org](https://my.telegram.org) ga kiring
2. `API development tools` → `api_id` va `api_hash` oling
3. [@BotFather](https://t.me/BotFather) dan bot yarating → `bot token` oling
4. Botni Maryam Travel jamoa guruhiga qo'shing
5. Guruh chat ID sini oling (masalan, [@userinfobot](https://t.me/userinfobot) yordamida)

### 2. Google Gemini API

[Google AI Studio](https://aistudio.google.com/apikey) dan API kalit oling.

### 3. Sozlash

```bash
cd maryam-travel-agent
cp .env.example .env
# .env faylini to'ldiring
```

```env
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=your_hash
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_ALERT_CHAT_ID=-1001234567890
TELEGRAM_ADMIN_IDS=123456789
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-2.0-flash
# Kanallarni bot orqali ham qo'shish mumkin: /qoshish @kanal
COMPETITOR_CHANNELS=
```

### 4. Bot orqali kanal boshqarish

Botni ishga tushirgandan so'ng, shaxsiy chatda yoki Maryam Travel guruhida quyidagi buyruqlardan foydalaning:

| Buyruq | Tavsif |
|--------|--------|
| `/kanallar` | Kuzatilayotgan kanallar ro'yxati |
| `/qoshish @kanal` | Yangi raqobatchi kanal qo'shish |
| `/qoshish @kanal1 @kanal2` | Bir nechta kanal qo'shish |
| `/ochirish @kanal` | Kanalni kuzatishdan olib tashlash |
| `/yordam` | Barcha buyruqlar |

**Misol:**
```
/qoshish @competitor_travel
/qoshish https://t.me/another_competitor
/ochirish @competitor_travel
/kanallar
```

Shaxsiy chatda faqat `@kanal_nomi` yuborish ham kanalni qo'shadi.

### 5. Ishga tushirish

```bash
pip install -r requirements.txt

# Birinchi marta: Telegram sessiyasini yaratish
python -c "from telethon import TelegramClient; from app.config import get_settings; s=get_settings(); TelegramClient(s.telegram_session_name, s.telegram_api_id, s.telegram_api_hash).start()"

# Tarixiy postlarni yuklash
python run.py sync

# Monitoring + API + Dashboard
python run.py all

# Faqat monitoring
python run.py monitor

# Faqat API/Dashboard
python run.py api
```

Dashboard: http://localhost:8000

### Docker

```bash
docker compose up -d
```

## API endpointlar

| Endpoint | Tavsif |
|----------|--------|
| `GET /` | Dashboard |
| `GET /api/dashboard` | Umumiy statistika |
| `GET /api/channels` | Kuzatilayotgan kanallar |
| `POST /api/channels` | Yangi kanal qo'shish |
| `GET /api/compare?destination=Antalya` | Turlarni solishtirish |
| `GET /api/reports` | Hisobotlar ro'yxati |
| `POST /api/reports/generate/daily` | Kunlik hisobot yaratish |

## Ishlash tartibi

1. **Monitoring** — har 60 soniyada (sozlanadi) raqobatchi kanallar tekshiriladi
2. **Yangi post** → darhol Maryam Travel guruhiga yuboriladi
3. **AI tahlil** → postdan tur ma'lumotlari ajratiladi
4. **Solishtirish** → o'xshash turlar guruhlanadi, eng arzon aniqlanadi
5. **Ogohlantirish** → narx o'zgarishi, yangi yo'nalish, aksiya bo'lsa xabar yuboriladi
6. **Hisobot** — har kuni/soat 08:00 va har hafta dushanba 09:00 da AI xulosa

## Kanal qo'shish

**Bot orqali (tavsiya etiladi):**
```
/qoshish @competitor_channel
```

**API orqali:**
```bash
curl -X POST http://localhost:8000/api/channels \
  -H "Content-Type: application/json" \
  -d '{"username": "competitor_channel"}'
```

**`.env` orqali (ixtiyoriy, boshlang'ich ro'yxat uchun):**
```env
COMPETITOR_CHANNELS=@kanal1,@kanal2
```

## Muhim eslatmalar

- Raqobatchi kanallar **public** bo'lishi kerak
- Birinchi ishga tushirishda Telethon sessiyasi yaratiladi (telefon raqam kerak)
- AI tahlil uchun Google Gemini API ishlatiladi (har post ~500-1000 token)
- Narx solishtirish USD ekvivalentida amalga oshiriladi
