import requests
import yfinance as yf
import pandas as pd
import time
from datetime import datetime

# ================= TELEGRAM BİLGİLERİ =================
BOT_TOKEN = "8699809703:AAF4CVhXgm4zCGvxJn5Oz-iIQZ4PtAGJQ10"
CHAT_ID = "8502482399"

# Taracak Pariteler (İstediğin kadar ekleyip çıkarabilirsin)
SYMBOLS = ["EURUSD=X", "GBPUSD=X", "BTC-USD", "XAUUSD=X"]

# Sinyallerin tekrar etmemesi için hafıza
sent_signals = {}

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"Telegram Hatasi: {e}")

def analyze_and_signal():
    global sent_signals
    
    for symbol in SYMBOLS:
        try:
            # H4 (4 Saatlik) verileri çek (En net swing zaman dilimi)
            df = yf.download(tickers=symbol, period="10d", interval="60m", progress=False)
            if df.empty or len(df) < 10:
                continue

            # MultiIndex temizliği
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            clean_symbol = symbol.replace("=X", "").replace("-USD", "USDT")
            
            # Son mum verileri
            c_close = float(df['Close'].iloc[-1])
            c_high  = float(df['High'].iloc[-1])
            c_low   = float(df['Low'].iloc[-1])
            
            p1_high = float(df['High'].iloc[-2])
            p1_low  = float(df['Low'].iloc[-2])
            
            p2_high = float(df['High'].iloc[-3])
            p2_low  = float(df['Low'].iloc[-3])

            # Swing High / Low (Kırılım Kontrolü İçin Son 10 Bar)
            recent_max = float(df['High'].iloc[-10:-2].max())
            recent_min = float(df['Low'].iloc[-10:-2].min())

            # FVG ve Yapı Kırılımı (BOS) Şartları
            bullish_fvg = c_low > p2_high
            bearish_fvg = c_high < p2_low
            
            bos_bullish = c_close > recent_max
            bos_bearish = c_close < recent_min

            current_time = str(df.index[-1])

            # ---------------- BUY (ALIM) SİNYALİ ----------------
            if bos_bullish and bullish_fvg:
                sig_key = f"{clean_symbol}_BUY_{current_time}"
                if sent_signals.get(clean_symbol) != sig_key:
                    entry = c_close
                    sl = min(p1_low, p2_low)
                    risk = entry - sl
                    tp = entry + (risk * 2.5)  # 1:2.5 Risk/Reward

                    msg = (
                        f"🚀 *GAINZALGO SWING BUY SİNYALİ*\n\n"
                        f"📌 *Parite:* #{clean_symbol}\n"
                        f"⏱ *Zaman Dilimi:* H4 (4 Saatlik)\n\n"
                        f"📥 *Giriş (BUY):* `{entry:.5f}`\n"
                        f"🛑 *Stop Loss (SL):* `{sl:.5f}`\n"
                        f"🎯 *Take Profit (TP):* `{tp:.5f}`\n\n"
                        f"💡 *Onay:* Market Structure Break + Bullish FVG\n"
                        f"📊 *Risk/Ödül:* 1 : 2.5"
                    )
                    send_telegram(msg)
                    sent_signals[clean_symbol] = sig_key

            # ---------------- SELL (SATIM) SİNYALİ ----------------
            elif bos_bearish and bearish_fvg:
                sig_key = f"{clean_symbol}_SELL_{current_time}"
                if sent_signals.get(clean_symbol) != sig_key:
                    entry = c_close
                    sl = max(p1_high, p2_high)
                    risk = sl - entry
                    tp = entry - (risk * 2.5)  # 1:2.5 Risk/Reward

                    msg = (
                        f"🔻 *GAINZALGO SWING SELL SİNYALİ*\n\n"
                        f"📌 *Parite:* #{clean_symbol}\n"
                        f"⏱ *Zaman Dilimi:* H4 (4 Saatlik)\n\n"
                        f"📥 *Giriş (SELL):* `{entry:.5f}`\n"
                        f"🛑 *Stop Loss (SL):* `{sl:.5f}`\n"
                        f"🎯 *Take Profit (TP):* `{tp:.5f}`\n\n"
                        f"💡 *Onay:* Market Structure Break + Bearish FVG\n"
                        f"📊 *Risk/Ödül:* 1 : 2.5"
                    )
                    send_telegram(msg)
                    sent_signals[clean_symbol] = sig_key

        except Exception as e:
            print(f"{symbol} taranirken hata olustu: {e}")

# ================= DÖNGÜ (7/24 TARAMA) =================
if __name__ == "__main__":
    send_telegram("🤖 *GainzAlgo Swing Bot Aktif!* Arka planda piyasa taranıyor...")
    while True:
        analyze_and_signal()
        # Her 5 dakikada bir piyasayı tara
        time.sleep(300)
