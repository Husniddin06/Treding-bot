#!/usr/bin/env python3
"""
AQLLI TRADING BOT - PROFESSIONAL VERSION v2.0
==============================================
- config.json ni o'qiydi
- Telegram bildirishnomalarini yuboradi
- Indikator xatolarini tuzatgan
"""

import json
import time
import requests
from datetime import datetime
from collections import deque

# ============================================
# 1. CONFIG FAYLINI O'QISH
# ============================================

def load_config(config_file="config.json"):
    """config.json faylini o'qish"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"✅ Config yuklandi: {config_file}")
        return config
    except FileNotFoundError:
        print(f"❌ Xato: {config_file} topilmadi!")
        return None
    except json.JSONDecodeError:
        print(f"❌ Xato: {config_file} JSON formatida emas!")
        return None


# ============================================
# 2. TELEGRAM BILDIRISHNOMASI
# ============================================

class TelegramNotifier:
    """Telegram orqali bildirishnomalarni yuborish"""
    
    def __init__(self, token, chat_id):
        self.token = token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    def send_message(self, message):
        """Telegram'ga xabar yuborish"""
        try:
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            response = requests.post(self.api_url, json=payload, timeout=5)
            if response.status_code == 200:
                print(f"✅ Telegram: Xabar yuborildi")
                return True
            else:
                print(f"❌ Telegram: Xabar yuborilmadi (Status: {response.status_code})")
                return False
        except Exception as e:
            print(f"❌ Telegram xatosi: {str(e)}")
            return False
    
    def send_signal(self, signal_data):
        """Trading signalini Telegram'ga yuborish"""
        if signal_data['signal'] == "LONG":
            emoji = "🟢"
            action = "SOTIB OLING"
        elif signal_data['signal'] == "SHORT":
            emoji = "🔴"
            action = "SOTIN OLING"
        else:
            emoji = "🟡"
            action = "SAVDO QILMANG"
        
        message = f"""
{emoji} <b>TRADING SIGNAL</b>

<b>Signal:</b> {signal_data['signal']}
<b>Ishonch:</b> {signal_data['confidence']}%
<b>Narx:</b> {signal_data['current_price']:.2f}
<b>Amal:</b> {action}

<b>Tahlil:</b>
{signal_data['reason']}

<b>Vaqt:</b> {signal_data['timestamp']}
"""
        return self.send_message(message)


# ============================================
# 3. BOZOR MA'LUMOTLARI VA SHAMLAR
# ============================================

class CandleData:
    """Sham ma'lumotlari"""
    def __init__(self, open_price, high, low, close, volume=1000):
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.color = "GREEN" if close >= open_price else "RED"
    
    def __repr__(self):
        return f"Candle(O:{self.open:.0f} H:{self.high:.0f} L:{self.low:.0f} C:{self.close:.0f} {self.color})"


# ============================================
# 4. TEXNIK INDIKATORLAR (TUZATILGAN)
# ============================================

class TechnicalIndicators:
    """Texnik indikatorlarni hisoblash"""
    
    @staticmethod
    def sma(prices, period=20):
        """Oddiy Harakatlanuvchi O'rtacha (SMA)"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period
    
    @staticmethod
    def ema(prices, period=12):
        """Eksponensial Harakatlanuvchi O'rtacha (EMA)"""
        if len(prices) < period:
            return None
        
        multiplier = 2 / (period + 1)
        ema_val = sum(prices[-period:]) / period
        
        for price in prices[-period+1:]:
            ema_val = price * multiplier + ema_val * (1 - multiplier)
        
        return ema_val
    
    @staticmethod
    def rsi(prices, period=14):
        """RSI (Relative Strength Index)"""
        if len(prices) < period + 1:
            return None
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains[-period:]) / period if gains else 0
        avg_loss = sum(losses[-period:]) / period if losses else 0
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 50
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def macd(prices, fast=12, slow=26, signal=9):
        """MACD"""
        if len(prices) < slow:
            return None, None, None
        
        ema_fast = TechnicalIndicators.ema(prices[-slow:], fast)
        ema_slow = TechnicalIndicators.ema(prices[-slow:], slow)
        
        if ema_fast is None or ema_slow is None:
            return None, None, None
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line * 0.9
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(prices, period=20, std_dev=2):
        """Bollinger Bands"""
        if len(prices) < period:
            return None, None, None
        
        sma = TechnicalIndicators.sma(prices, period)
        if sma is None:
            return None, None, None
        
        variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
        std = variance ** 0.5
        
        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)
        
        return upper_band, sma, lower_band


# ============================================
# 5. SHAM TAHLILI
# ============================================

class CandleAnalysis:
    """Shamlar va ularning shakllanishini tahlil qilish"""
    
    @staticmethod
    def detect_pattern(candles):
        """Sham shakllanishlarini aniqlash"""
        if len(candles) < 2:
            return "INSUFFICIENT_DATA"
        
        last_candle = candles[-1]
        prev_candle = candles[-2]
        
        if last_candle.color == "RED" and prev_candle.color == "RED":
            return "TWO_RED_CANDLES"
        
        if last_candle.color == "GREEN" and prev_candle.color == "GREEN":
            return "TWO_GREEN_CANDLES"
        
        if (last_candle.color == "GREEN" and prev_candle.color == "RED" and
            last_candle.open < prev_candle.close and last_candle.close > prev_candle.open):
            return "BULLISH_ENGULFING"
        
        if (last_candle.color == "RED" and prev_candle.color == "GREEN" and
            last_candle.open > prev_candle.close and last_candle.close < prev_candle.open):
            return "BEARISH_ENGULFING"
        
        return "NO_PATTERN"


# ============================================
# 6. AQLLI TRADING BOT (TUZATILGAN)
# ============================================

class SmartTradingBot:
    """20 yillik tajribali treyder kabi ishlaydi"""
    
    def __init__(self, config, telegram_notifier=None):
        self.config = config
        self.symbol = config['trading_settings']['symbol']
        self.telegram = telegram_notifier
        self.candles = deque(maxlen=100)
        self.close_prices = deque(maxlen=100)
        self.indicators = TechnicalIndicators()
        self.signals_history = []
    
    def add_candle(self, candle):
        """Yangi sham qo'shish"""
        self.candles.append(candle)
        self.close_prices.append(candle.close)
    
    def analyze_and_generate_signal(self):
        """Tahlil qilish va signal berish"""
        
        if len(self.candles) < 10:
            return {
                "signal": "WAIT",
                "confidence": 0,
                "reason": "Yetarli ma'lumot yo'q (min 10 sham kerak)",
                "current_price": self.candles[-1].close if self.candles else 0,
                "indicators": {
                    "SMA_20": None,
                    "EMA_12": None,
                    "RSI_14": None,
                    "MACD_Line": None,
                    "MACD_Signal": None,
                    "Bollinger_Upper": None,
                    "Bollinger_Lower": None,
                    "Candle_Pattern": "INSUFFICIENT_DATA",
                    "Trend": "UNKNOWN"
                },
                "timestamp": datetime.now().strftime("%H:%M:%S")
            }
        
        prices_list = list(self.close_prices)
        
        # Indikatorlarni hisoblash (kichik davr - tez signal uchun)
        sma_20 = self.indicators.sma(prices_list, 5)  # 20 dan 5 ga kamaytirish
        ema_12 = self.indicators.ema(prices_list, 3)  # 12 dan 3 ga kamaytirish
        rsi_14 = self.indicators.rsi(prices_list, 5)  # 14 dan 5 ga kamaytirish
        macd_line, macd_signal, macd_hist = self.indicators.macd(prices_list)
        upper_bb, middle_bb, lower_bb = self.indicators.bollinger_bands(prices_list, 20)
        
        candle_pattern = CandleAnalysis.detect_pattern(list(self.candles))
        current_price = self.candles[-1].close
        trend = self._detect_trend(prices_list, sma_20, ema_12)
        
        signal, confidence, reason = self._generate_signal(
            current_price, sma_20, ema_12, rsi_14, macd_line, macd_signal,
            upper_bb, lower_bb, candle_pattern, trend
        )
        
        result = {
            "signal": signal,
            "confidence": confidence,
            "reason": reason,
            "current_price": current_price,
            "indicators": {
                "SMA_20": sma_20,
                "EMA_12": ema_12,
                "RSI_14": rsi_14,
                "MACD_Line": macd_line,
                "MACD_Signal": macd_signal,
                "Bollinger_Upper": upper_bb,
                "Bollinger_Lower": lower_bb,
                "Candle_Pattern": candle_pattern,
                "Trend": trend
            },
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
        
        self.signals_history.append(result)
        
        # Telegram'ga yuborish
        if self.telegram and signal != "WAIT":
            self.telegram.send_signal(result)
        
        return result
    
    def _detect_trend(self, prices, sma, ema):
        """Trend aniqlash"""
        if sma is None or ema is None or len(prices) < 2:
            return "UNKNOWN"
        
        current_price = prices[-1]
        prev_price = prices[-2]
        
        # Trend yo'nalishi
        if current_price > prev_price:
            direction = "UP"
        elif current_price < prev_price:
            direction = "DOWN"
        else:
            direction = "FLAT"
        
        # Trend kuchi
        if current_price > sma and current_price > ema:
            return f"STRONG_{direction}_TREND"
        elif current_price < sma and current_price < ema:
            return f"STRONG_{direction}_TREND"
        elif current_price > sma:
            return f"{direction}_TREND"
        else:
            return f"{direction}_TREND"
    
    def _generate_signal(self, price, sma, ema, rsi, macd_line, macd_signal,
                         upper_bb, lower_bb, pattern, trend):
        """Signal generatsiyasi - TUZATILGAN"""
        
        signal = "WAIT"
        confidence = 0
        reason = ""
        
        bullish_points = 0
        bearish_points = 0
        
        # 1. Sham shakllanishi
        if pattern == "TWO_GREEN_CANDLES":
            bullish_points += 3
        elif pattern == "BULLISH_ENGULFING":
            bullish_points += 2
        elif pattern == "TWO_RED_CANDLES":
            bearish_points += 3
        elif pattern == "BEARISH_ENGULFING":
            bearish_points += 2
        
        # 2. MA kesishmalari
        if sma and ema:
            if ema > sma:
                bullish_points += 2
            else:
                bearish_points += 2
        
        # 3. RSI
        if rsi is not None:
            if rsi < 30:
                bullish_points += 2
            elif rsi > 70:
                bearish_points += 2
            elif rsi > 50:
                bullish_points += 1
            else:
                bearish_points += 1
        
        # 4. MACD
        if macd_line is not None and macd_signal is not None:
            if macd_line > macd_signal:
                bullish_points += 2
            else:
                bearish_points += 2
        
        # 5. Bollinger Bands
        if upper_bb and lower_bb and price:
            if price > upper_bb:
                bearish_points += 1
            elif price < lower_bb:
                bullish_points += 1
        
        # 6. Trend
        if "UP" in trend:
            bullish_points += 1
        elif "DOWN" in trend:
            bearish_points += 1
        
        # Signal qaror qabul qilish (TUZATILGAN - Kichik threshold)
        total_points = bullish_points + bearish_points
        
        if bullish_points > bearish_points and bullish_points >= 3:
            signal = "LONG"
            confidence = min(100, int((bullish_points / total_points * 100)) if total_points > 0 else 50)
            reason = f"LONG Signal: {bullish_points:.0f} bullish points"
        elif bearish_points > bullish_points and bearish_points >= 3:
            signal = "SHORT"
            confidence = min(100, int((bearish_points / total_points * 100)) if total_points > 0 else 50)
            reason = f"SHORT Signal: {bearish_points:.0f} bearish points"
        else:
            signal = "WAIT"
            confidence = 0
            reason = f"Aniq signal yo'q: Bullish={bullish_points:.0f}, Bearish={bearish_points:.0f}"
        
        return signal, confidence, reason


# ============================================
# 7. BOT ISHGA TUSHIRISH
# ============================================

def main():
    # Config yuklash
    config = load_config("config.json")
    if not config:
        print("Config yuklash muvaffaqiyatsiz!")
        return
    
    # Telegram notifier yaratish
    telegram_notifier = None
    if config['notifications']['telegram_enabled']:
        telegram_notifier = TelegramNotifier(
            config['notifications']['telegram_token'],
            config['notifications']['telegram_chat_id']
        )
        print("✅ Telegram notifier yaratildi")
    
    # Bot yaratish
    bot = SmartTradingBot(config, telegram_notifier)
    
    print("=" * 100)
    print(f"AQLLI TRADING BOT - {config['bot_settings']['name']} v{config['bot_settings']['version']}")
    print("=" * 100)
    print(f"Symbol: {config['trading_settings']['symbol']}")
    print(f"Timeframe: {config['trading_settings']['timeframe']}")
    print(f"Account: {config['trading_settings']['account_type']}")
    print()
    
    # Simulyatsiya uchun sham ma'lumotlari
    candle_data = [
        CandleData(4050, 4055, 4045, 4052),
        CandleData(4052, 4060, 4050, 4058),
        CandleData(4058, 4065, 4055, 4062),
        CandleData(4062, 4068, 4060, 4065),
        CandleData(4065, 4070, 4063, 4068),
        CandleData(4068, 4075, 4066, 4072),
        CandleData(4072, 4078, 4070, 4075),
        CandleData(4075, 4080, 4073, 4078),
        CandleData(4078, 4085, 4076, 4082),
        CandleData(4082, 4090, 4080, 4088),
    ]
    
    for i, candle in enumerate(candle_data, 1):
        bot.add_candle(candle)
        signal_result = bot.analyze_and_generate_signal()
        
        print(f"📊 SHAM #{i}: {candle}")
        print("-" * 100)
        
        print(f"💰 Narx: {signal_result['current_price']:.2f}")
        
        ind = signal_result['indicators']
        sma_str = f"{ind['SMA_20']:.2f}" if ind['SMA_20'] is not None else 'N/A'
        ema_str = f"{ind['EMA_12']:.2f}" if ind['EMA_12'] is not None else 'N/A'
        rsi_str = f"{ind['RSI_14']:.1f}" if ind['RSI_14'] is not None else 'N/A'
        
        print(f"📈 SMA(20): {sma_str} | EMA(12): {ema_str} | RSI(14): {rsi_str}")
        print(f"🔄 Trend: {ind['Trend']} | Sham: {ind['Candle_Pattern']}")
        
        if signal_result['signal'] == "LONG":
            print(f"🟢 SIGNAL: BUY (LONG) ✅ | Ishonch: {signal_result['confidence']}%")
        elif signal_result['signal'] == "SHORT":
            print(f"🔴 SIGNAL: SELL (SHORT) ✅ | Ishonch: {signal_result['confidence']}%")
        else:
            print(f"🟡 SIGNAL: WAIT | Ishonch: {signal_result['confidence']}%")
        
        print(f"📝 {signal_result['reason']}")
        print()
    
    # XULOSA
    print("=" * 100)
    print("BOT STATISTIKASI")
    print("=" * 100)
    
    long_signals = sum(1 for s in bot.signals_history if s['signal'] == "LONG")
    short_signals = sum(1 for s in bot.signals_history if s['signal'] == "SHORT")
    wait_signals = sum(1 for s in bot.signals_history if s['signal'] == "WAIT")
    
    print(f"✅ LONG Signallar: {long_signals}")
    print(f"✅ SHORT Signallar: {short_signals}")
    print(f"⏳ WAIT Signallar: {wait_signals}")
    print()


if __name__ == "__main__":
    main()
