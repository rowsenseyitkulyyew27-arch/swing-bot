import os
from tradingview_ta import TA_Handler, Interval
from telegram import Bot
import asyncio

# TELEGRAM BİLGİLERİN (Burayı doldur)
TELEGRAM_TOKEN = "8644028444:AAEaC1NAAZXkQ-S2PZRZyMnS_k2pFABwXD"
CHAT_ID = "8502482399"

# Takip edilecek majör coinler (Swing için en güvenliler)
COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "AVAXUSDT", "LINKUSDT", "BNBUSDT"]

def get_analysis(symbol):
    try:
        handler = TA_Handler(
            symbol=symbol,
            screener="crypto",
            exchange="BINANCE",
            interval=Interval.INTERVAL_1_DAY # 1 Günlük Grafik (Swing)
        )
        analysis = handler.get_analysis()
        return {
            "symbol": symbol,
            "recommendation": analysis.summary["RECOMMENDATION"],
            "buy": analysis.summary["BUY"],
            "sell": analysis.summary["SELL"],
            "rsi": round(analysis.indicators["RSI"], 2),
            "close": analysis.indicators["close"]
        }
    except:
        return None

async def main():
    bot = Bot(token=TELEGRAM_TOKEN)
    best_coin = None
    max_buy = 0

    # Tüm coinleri tara, en yüksek "STRONG_BUY" (Güçlü Al) olanı seç
    for coin in COINS:
        res = get_analysis(coin)
        if res and res["recommendation"] == "STRONG_BUY":
            if res["buy"] > max_buy:
                max_buy = res["buy"]
                best_coin = res

    # Mesajı Gönder
    if best_coin:
        mesaj = (
            f"🎯 **GÜNLÜK SWING TRADER SİNYALİ** 🎯\n\n"
            f"🪙 **Varlık:** #{best_coin['symbol']}\n"
            f"💰 **Fiyat:** ${best_coin['close']}\n"
            f"📊 **Durum:** 🔥 GÜÇLÜ AL\n"
            f"📈 **İndikatör Desteği:** {best_coin['buy']} adet AL sinyali\n"
            f"🧪 **RSI (14):** {best_coin['rsi']}\n\n"
            f"⚠️ *Not: Swing trade pozisyonları günlerce sürebilir. Acele etmeyin.*"
        )
    else:
        mesaj = "🔍 **Günlük Tarama:** Bugün kriterlere uyan 'Güçlü Al' sinyali veren majör coin bulunamadı. Nakitte beklemeye devam!"

    await bot.send_message(chat_id=CHAT_ID, text=mesaj, parse_mode="Markdown")

if __name__ == "__main__":
    asyncio.run(main())
