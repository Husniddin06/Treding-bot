# Smart Trading Bot - Professional Version

## Tavsif

Bu **Aqlli Trading Bot** 20 yillik tajribali treyder kabi ishlaydi. Bot bozor harakatlarini chuqur tahlil qiladi, shamlarni (candlesticks) va texnik indikatorlarni birlashtirgan holda aniq savdo signallarini (LONG/SHORT) beradi.

## Asosiy Xususiyatlari

### 1. Shamlar Tahlili (Candlestick Analysis)
- **Ikki Qizil Sham:** Kuchli pasayish belgisi (SHORT signal)
- **Ikki Yashil Sham:** Kuchli ko'tarilish belgisi (LONG signal)
- **Engulfing Patterns:** Trend o'zgarishining potentsial belgisi
- **Doji, Hammer, Hanging Man:** Bozorning noaniqligini ko'rsatadi

### 2. Texnik Indikatorlar (Advanced Indicators)
- **SMA (Simple Moving Average):** Trend yo'nalishini aniqlash
- **EMA (Exponential Moving Average):** Tez trend o'zgarishlariga javob berish
- **RSI (Relative Strength Index):** Overbought (70+) / Oversold (30-) holatlarini aniqlash
- **MACD (Moving Average Convergence Divergence):** Trendning kuchi va impulsi
- **Bollinger Bands:** Volatillik va narx harakatlarini tahlil qilish

### 3. Confluence (Bir Nechta Tasdiqlash)
Bot bir nechta indikator va sham shakllanishlarini birlashtiradi. Faqat qat'iy signallar beradi (3+ ta tasdiqlash bo'lganda).

### 4. Ishonch Darajasi (Confidence Level)
Har bir signal uchun ishonch foizini beradi (0-100%). Qanchaga ko'p tasdiqlash bo'lsa, ishonch shunchalik yuqori.

## Fayllar Tuzilishi

```
trading-bot/
├── README.md                           # Bu fayl
├── smart_trading_bot.py               # Asosiy bot kodi
├── smart_trading_bot_specification.md # Bot spesifikatsiyasi
├── config.json                        # Konfiguratsiya fayli
├── requirements.txt                   # Python kutubxonalari
├── logs/                              # Log fayllar
│   └── trading_bot.log
└── data/                              # Bozor ma'lumotlari
    └── historical_data.csv
```

## O'rnatish va Ishga Tushirish

### 1. Kutubxonalarni O'rnatish

```bash
pip install -r requirements.txt
```

### 2. Konfiguratsiyani O'zgartirish

`config.json` faylini o'zingizning parametrlaringiz bilan o'zgartiring:

```json
{
  "symbol": "GOLD",
  "timeframe": "1m",
  "sma_period": 20,
  "ema_period": 12,
  "rsi_period": 14,
  "broker": "MetaTrader5",
  "account_type": "demo"
}
```

### 3. Botni Ishga Tushirish

```bash
python3 smart_trading_bot.py
```

## Signal Tipi va Ma'nosi

| Signal | Ma'nosi | Amal |
|--------|---------|------|
| **LONG** | Narx ko'tarilish ehtimoli yuqori | SOTIB OLING |
| **SHORT** | Narx pasayish ehtimoli yuqori | SOTIN OLING |
| **WAIT** | Aniq signal yo'q | SAVDO QILMANG |

## Ishonch Darajasi

- **90-100%:** Juda kuchli signal - maksimal lot bilan savdo qiling
- **70-89%:** Kuchli signal - o'rtacha lot bilan savdo qiling
- **50-69%:** O'rtacha signal - kichik lot bilan savdo qiling
- **0-49%:** Zaif signal - savdo qilmang yoki ehtiyotkorlik bilan

## Bot Qanday Ishlaydi?

### Tahlil Jarayoni

1. **Shamlarni Tahlil Qilish:** Oxirgi 2-3 ta shamning shakli va rangi
2. **Indikatorlarni Hisoblash:** SMA, EMA, RSI, MACD, Bollinger Bands
3. **Confluence Tekshirish:** Bir nechta indikator bir-biriga qancha rozi
4. **Signal Berish:** Agar 3+ ta tasdiqlash bo'lsa, LONG/SHORT signal beradi

### Misol: Kuchli LONG Signal

```
✓ Ikki yashil sham paydo bo'ldi
✓ EMA > SMA (Uptrend)
✓ RSI < 30 (Oversold - ko'tarilish ehtimoli)
✓ MACD chizig'i Signal chizig'idan yuqoriga kesib o'tdi
✓ Narx Bollinger Bandining pastki qismidan ko'tarilmoqda
→ SIGNAL: LONG (Ishonch: 95%)
```

## Real Trading da Ishlatish

### MetaTrader 5 (MT5)

Bot MQL5 tilida Expert Advisor (EA) sifatida yozilishi mumkin:

```mql5
// MQL5 da bot yaratish
// 1. Python kodi MQL5 ga o'tkaziladi
// 2. EA sifatida MT5 platformasiga yuklanadi
// 3. Bot avtomatik ravishda signallarni beradi va savdo qiladi
```

### Trendo Platformasi

Bot Python orqali Trendo API'ga ulangan holda:

```python
# Trendo API orqali signal yuborish
# 1. Bot signal beradi
# 2. Siz signalni ko'rasiz
// 3. Siz BUY/SELL tugmasini bosasiz
```

### Telegram Bot

Bot Telegram orqali signallarni yuboradi:

```
🟢 LONG Signal: GOLD
Ishonch: 95%
Narx: 4120.50
Amal: SOTIB OLING
```

## Risk Boshqaruvi

### Muhim Qoidalar

1. **Stop Loss:** Har doim Stop Loss qo'ying (narx 2% pastga tushsa, pozitsiya yopiladi)
2. **Take Profit:** Foyda olish darajasini belgilang (narx 5% ko'tarilsa, pozitsiya yopiladi)
3. **Position Size:** Katta leverage ishlatmang (1:10 yoki 1:50 tavsiya etiladi)
4. **Demo Hisobda Sinash:** Real pul bilan ishlashdan oldin demo hisobda yaxshi sinab ko'ring
5. **Dnevnik Yozish:** Barcha savdo amallarini log fayliga yozib, tahlil qiling

## Backtesting (O'tmishdagi Ma'lumotlar Asosida Sinash)

```bash
python3 backtest.py --symbol GOLD --period 2023-2024 --initial_capital 10000
```

Backtesting natijasi:
- Umumiy savdo soni
- Yutgan savdolar soni
- Yo'qolgan savdolar soni
- Win Rate (%)
- Profit Factor
- Maximum Drawdown

## Loglash

Bot barcha harakatlarini `logs/trading_bot.log` fayliga yozadi:

```
2024-01-15 10:30:45 - INFO - Bot started
2024-01-15 10:31:00 - SIGNAL - LONG detected for GOLD (Confidence: 95%)
2024-01-15 10:31:05 - TRADE - Opened LONG position: 1.0 lot at 4120.50
2024-01-15 10:31:30 - TRADE - Closed LONG position: Profit +$150
```

## Texnik Talablar

- **Python Version:** 3.8 yoki undan yuqori
- **Kutubxonalar:** pandas, numpy, ta-lib (technical analysis)
- **Bozor Ma'lumotlari:** MetaTrader 5, Trendo yoki boshqa broker API

## Muammolarni Hal Qilish

### Muammo: Bot signal bermaydi

**Yechim:** Indikatorlar hisoblash uchun yetarli ma'lumot yo'q. Eng kamida 20 ta sham tahlil qilishi kerak.

### Muammo: Juda ko'p WAIT signali

**Yechim:** Confluence darajasini kamaytiring yoki indikator parametrlarini o'zgartiring.

### Muammo: Savdo natijasi yomon

**Yechim:** Backtesting qiling va parametrlarni sozlang. Real pul bilan ishlashdan oldin demo hisobda yaxshi sinab ko'ring.

## Litsenziya

MIT License - Batafsil uchun LICENSE faylini ko'ring.

## Muallif

**Manus AI** - Trading Bot Development

## Bog'lanish

Savollar yoki takliflar bo'lsa, GitHub Issues orqali yozing.

---

**Eslatma:** Bu bot faqat ta'limiy maqsadlarda ishlatiladi. Real pul bilan savdo qilishdan oldin, moliyaviy maslahatchi bilan maslahatlashing va barcha xavflarni tushuning.
