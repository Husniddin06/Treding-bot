#!/usr/bin/env python3
"""
AQLLI TRADING BOT - PROFESSIONAL VERSION
=========================================
20 yillik tajribali treyder kabi ishlaydi.
Shamlar, indikatorlar va trend tahlilini birlashtirib signal beradi.
"""

import json
from datetime import datetime
from collections import deque

# ============================================
# 1. BOZOR MA'LUMOTLARI VA SHAMLAR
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
# 2. TEXNIK INDIKATORLAR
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
    def ema(prices, period=20):
        """Eksponensial Harakatlanuvchi O'rtacha (EMA)"""
        if len(prices) < period:
            return None
        
        multiplier = 2 / (period + 1)
        ema_val = sum(prices[-period:]) / period  # Birinchi EMA = SMA
        
        for price in prices[-period+1:]:
            ema_val = price * multiplier + ema_val * (1 - multiplier)
        
        return ema_val
    
    @staticmethod
    def rsi(prices, period=14):
        """RSI (Relative Strength Index) - 0 dan 100 gacha"""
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
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 50
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def macd(prices, fast=12, slow=26, signal=9):
        """MACD (Moving Average Convergence Divergence)"""
        if len(prices) < slow:
            return None, None, None
        
        ema_fast = TechnicalIndicators.ema(prices, fast)
        ema_slow = TechnicalIndicators.ema(prices, slow)
        
        if ema_fast is None or ema_slow is None:
            return None, None, None
        
        macd_line = ema_fast - ema_slow
        
        # Signal line (EMA of MACD)
        # Soddalik uchun, signal line = MACD line o'rtacha
        signal_line = macd_line * 0.9 + (ema_fast - ema_slow) * 0.1
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(prices, period=20, std_dev=2):
        """Bollinger Bands"""
        if len(prices) < period:
            return None, None, None
        
        sma = TechnicalIndicators.sma(prices, period)
        
        # Standart og'ish hisoblash
        variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
        std = variance ** 0.5
        
        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)
        
        return upper_band, sma, lower_band


# ============================================
# 3. SHAM TAHLILI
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
        
        # Ikki qizil sham (Two Red Candles) - Bearish
        if last_candle.color == "RED" and prev_candle.color == "RED":
            return "TWO_RED_CANDLES"
        
        # Ikki yashil sham (Two Green Candles) - Bullish
        if last_candle.color == "GREEN" and prev_candle.color == "GREEN":
            return "TWO_GREEN_CANDLES"
        
        # Engulfing Pattern - Bullish
        if (last_candle.color == "GREEN" and prev_candle.color == "RED" and
            last_candle.open < prev_candle.close and last_candle.close > prev_candle.open):
            return "BULLISH_ENGULFING"
        
        # Engulfing Pattern - Bearish
        if (last_candle.color == "RED" and prev_candle.color == "GREEN" and
            last_candle.open > prev_candle.close and last_candle.close < prev_candle.open):
            return "BEARISH_ENGULFING"
        
        return "NO_PATTERN"


# ============================================
# 4. AQLLI TRADING BOT
# ============================================

class SmartTradingBot:
    """20 yillik tajribali treyder kabi ishlaydi"""
    
    def __init__(self, symbol="GOLD"):
        self.symbol = symbol
        self.candles = deque(maxlen=100)  # Oxirgi 100 ta sham
        self.close_prices = deque(maxlen=100)
        self.indicators = TechnicalIndicators()
        self.signals_history = []
    
    def add_candle(self, candle):
        """Yangi sham qo'shish"""
        self.candles.append(candle)
        self.close_prices.append(candle.close)
    
    def analyze_and_generate_signal(self):
        """Tahlil qilish va signal berish"""
        
        if len(self.candles) < 5:
            current_price = self.candles[-1].close if self.candles else 0
            return {
                "signal": "WAIT",
                "confidence": 0,
                "reason": "Yetarli ma'lumot yo'q",
                "current_price": current_price,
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
        
        # Indikatorlarni hisoblash
        prices_list = list(self.close_prices)
        
        sma_20 = self.indicators.sma(prices_list, 20)
        ema_12 = self.indicators.ema(prices_list, 12)
        rsi_14 = self.indicators.rsi(prices_list, 14)
        macd_line, macd_signal, macd_hist = self.indicators.macd(prices_list)
        upper_bb, middle_bb, lower_bb = self.indicators.bollinger_bands(prices_list, 20)
        
        # Sham tahlili
        candle_pattern = CandleAnalysis.detect_pattern(list(self.candles))
        
        # Hozirgi narx
        current_price = self.candles[-1].close
        
        # Trend aniqlash
        trend = self._detect_trend(prices_list, sma_20, ema_12)
        
        # Signal logikasi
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
            }
        }
        result["timestamp"] = datetime.now().strftime("%H:%M:%S")
        
        self.signals_history.append(result)
        return result
    
    def _detect_trend(self, prices, sma, ema):
        """Trend aniqlash"""
        if sma is None or ema is None:
            return "UNKNOWN"
        
        current_price = prices[-1]
        
        if current_price > sma and current_price > ema:
            return "STRONG_UPTREND"
        elif current_price < sma and current_price < ema:
            return "STRONG_DOWNTREND"
        elif current_price > sma:
            return "UPTREND"
        elif current_price < sma:
            return "DOWNTREND"
        else:
            return "SIDEWAYS"
    
    def _generate_signal(self, price, sma, ema, rsi, macd_line, macd_signal,
                         upper_bb, lower_bb, pattern, trend):
        """Signal generatsiyasi - Confluence (Bir nechta tasdiqlash)"""
        
        signal = "WAIT"
        confidence = 0
        reason = ""
        
        bullish_points = 0
        bearish_points = 0
        
        # 1. Sham shakllanishi
        if pattern == "TWO_GREEN_CANDLES":
            bullish_points += 2
        elif pattern == "BULLISH_ENGULFING":
            bullish_points += 1.5
        elif pattern == "TWO_RED_CANDLES":
            bearish_points += 2
        elif pattern == "BEARISH_ENGULFING":
            bearish_points += 1.5
        
        # 2. MA kesishmalari
        if sma and ema:
            if ema > sma:
                bullish_points += 1
            else:
                bearish_points += 1
        
        # 3. RSI
        if rsi:
            if rsi < 30:
                bullish_points += 1.5  # Oversold
            elif rsi > 70:
                bearish_points += 1.5  # Overbought
            elif rsi > 50:
                bullish_points += 0.5
            else:
                bearish_points += 0.5
        
        # 4. MACD
        if macd_line and macd_signal:
            if macd_line > macd_signal:
                bullish_points += 1
            else:
                bearish_points += 1
        
        # 5. Bollinger Bands
        if upper_bb and lower_bb:
            if price > upper_bb:
                bearish_points += 0.5  # Overbought
            elif price < lower_bb:
                bullish_points += 0.5  # Oversold
        
        # 6. Trend
        if "UPTREND" in trend:
            bullish_points += 1
        elif "DOWNTREND" in trend:
            bearish_points += 1
        
        # Signal qaror qabul qilish
        if bullish_points > bearish_points + 2:
            signal = "LONG"
            confidence = min(100, int((bullish_points / 10) * 100))
            reason = f"Kuchli LONG signal: {bullish_points:.1f} bullish points"
        elif bearish_points > bullish_points + 2:
            signal = "SHORT"
            confidence = min(100, int((bearish_points / 10) * 100))
            reason = f"Kuchli SHORT signal: {bearish_points:.1f} bearish points"
        else:
            signal = "WAIT"
            confidence = 0
            reason = f"Aniq signal yo'q: Bullish={bullish_points:.1f}, Bearish={bearish_points:.1f}"
        
        return signal, confidence, reason


# ============================================
# 5. BOT ISHGA TUSHIRISH
# ============================================

def main():
    print("=" * 100)
    print("AQLLI TRADING BOT - PROFESSIONAL VERSION")
    print("20 yillik tajribali treyder kabi ishlaydi")
    print("=" * 100)
    print()
    
    # Bot yaratish
    bot = SmartTradingBot(symbol="GOLD")
    
    # Simulyatsiya uchun sham ma'lumotlari
    candle_data = [
        CandleData(4050, 4055, 4045, 4052),  # Sham 1
        CandleData(4052, 4060, 4050, 4058),  # Sham 2 - Yashil
        CandleData(4058, 4065, 4055, 4062),  # Sham 3 - Yashil (Bullish)
        CandleData(4062, 4068, 4060, 4065),  # Sham 4 - Yashil
        CandleData(4065, 4070, 4063, 4068),  # Sham 5 - Yashil
        CandleData(4068, 4075, 4066, 4072),  # Sham 6 - Yashil
        CandleData(4072, 4078, 4070, 4075),  # Sham 7 - Yashil
        CandleData(4075, 4080, 4073, 4078),  # Sham 8 - Yashil
        CandleData(4078, 4085, 4076, 4082),  # Sham 9 - Yashil
        CandleData(4082, 4090, 4080, 4088),  # Sham 10 - Yashil
    ]
    
    # Shamlarni qo'shish va signal berish
    for i, candle in enumerate(candle_data, 1):
        bot.add_candle(candle)
        signal_result = bot.analyze_and_generate_signal()
        
        print(f"📊 SHAM #{i}: {candle}")
        print("-" * 100)
        
        print(f"⏰ Vaqt: {signal_result['timestamp']}")
        print(f"💰 Hozirgi Narx: {signal_result['current_price']:.2f}")
        
        # Indikatorlarni ko'rsatish
        ind = signal_result['indicators']
        sma_str = f"{ind['SMA_20']:.2f}" if ind['SMA_20'] is not None else 'N/A'
        ema_str = f"{ind['EMA_12']:.2f}" if ind['EMA_12'] is not None else 'N/A'
        rsi_str = f"{ind['RSI_14']:.1f}" if ind['RSI_14'] is not None else 'N/A'
        macd_str = f"{ind['MACD_Line']:.4f}" if ind['MACD_Line'] is not None else 'N/A'
        macd_sig_str = f"{ind['MACD_Signal']:.4f}" if ind['MACD_Signal'] is not None else 'N/A'
        bb_lower_str = f"{ind['Bollinger_Lower']:.2f}" if ind['Bollinger_Lower'] is not None else 'N/A'
        bb_upper_str = f"{ind['Bollinger_Upper']:.2f}" if ind['Bollinger_Upper'] is not None else 'N/A'
        
        print(f"📈 SMA(20): {sma_str}")
        print(f"📈 EMA(12): {ema_str}")
        print(f"📊 RSI(14): {rsi_str}")
        print(f"📉 MACD: {macd_str} (Signal: {macd_sig_str})")
        print(f"🎯 Bollinger Bands: [{bb_lower_str}, {bb_upper_str}]")
        print(f"🔄 Sham Shakli: {ind['Candle_Pattern']}")
        print(f"📊 Trend: {ind['Trend']}")
        
        # SIGNAL
        if signal_result['signal'] == "LONG":
            print(f"🟢 SIGNAL: BUY (LONG) ✅ | Ishonch: {signal_result['confidence']}%")
            print(f"   → OLTIN SOTIB OLING")
        elif signal_result['signal'] == "SHORT":
            print(f"🔴 SIGNAL: SELL (SHORT) ✅ | Ishonch: {signal_result['confidence']}%")
            print(f"   → OLTIN SOTIN OLING")
        else:
            print(f"🟡 SIGNAL: WAIT (KUTISH) | Ishonch: {signal_result['confidence']}%")
            print(f"   → SAVDO QILMANG")
        
        print(f"📝 Sabab: {signal_result['reason']}")
        print()
    
    # XULOSA
    print("=" * 100)
    print("BOT STATISTIKASI")
    print("=" * 100)
    
    long_signals = sum(1 for s in bot.signals_history if s['signal'] == "LONG")
    short_signals = sum(1 for s in bot.signals_history if s['signal'] == "SHORT")
    wait_signals = sum(1 for s in bot.signals_history if s['signal'] == "WAIT")
    avg_confidence = sum(s['confidence'] for s in bot.signals_history) / len(bot.signals_history) if bot.signals_history else 0
    
    print(f"✅ LONG Signallar: {long_signals}")
    print(f"✅ SHORT Signallar: {short_signals}")
    print(f"⏳ WAIT Signallar: {wait_signals}")
    print(f"📊 O'rtacha Ishonch: {avg_confidence:.1f}%")
    print()
    print("=" * 100)


if __name__ == "__main__":
    main()
