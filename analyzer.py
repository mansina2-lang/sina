import os
import requests
import pandas as pd
import pandas_ta as ta

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# نگاشت نماد به ID در CoinGecko
COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "TON": "the-open-network",
}


def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
        timeout=15,
    )
    resp.raise_for_status()


def fetch_history_usd(coin_id: str) -> pd.Series | None:
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": "usd", "days": "30"}
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    prices = data.get("prices", [])
    if not prices:
        return None
    s = pd.Series([p[1] for p in prices], dtype="float64")
    return s


def run_analysis():
    print("شروع تحلیل رمزارزها...", flush=True)
    lines = ["📊 *گزارش تحلیل رمزارزها (دلاری - ۳۰ روزه)*\n"]

    for sym, coin_id in COINS.items():
        print(f"در حال دریافت دیتای {sym}...", flush=True)
        try:
            closes = fetch_history_usd(coin_id)
            if closes is None or len(closes) < 25:
                lines.append(f"• *{sym}*: دیتای کافی یافت نشد")
                continue

            df = pd.DataFrame({"close": closes})
            df["RSI"] = ta.rsi(df["close"], length=14)
            df["EMA_20"] = ta.ema(df["close"], length=20)

            last_price = float(df["close"].iloc[-1])
            prev_price = float(df["close"].iloc[-2])
            chg = ((last_price - prev_price) / prev_price) * 100 if prev_price else 0.0

            rsi_val = float(df["RSI"].iloc[-1]) if pd.notna(df["RSI"].iloc[-1]) else 0.0
            ema_val = float(df["EMA_20"].iloc[-1]) if pd.notna(df["EMA_20"].iloc[-1]) else last_price

            if rsi_val < 30:
                tag = "🟢 اشباع فروش"
            elif rsi_val > 70:
                tag = "🔴 اشباع خرید"
            elif last_price > ema_val:
                tag = "📈 بالای EMA20"
            else:
                tag = "⚪ زیر EMA20"

            price_fmt = f"{last_price:,.2f}" if last_price >= 1 else f"{last_price:.4f}"
            lines.append(
                f"• *{sym}* | `${price_fmt}` ({chg:+.1f}%) | RSI: `{rsi_val:.1f}` | {tag}"
            )
            print(f"تحلیل {sym} انجام شد.", flush=True)

        except Exception as e:
            print(f"خطا در {sym}: {e}", flush=True)
            lines.append(f"• *{sym}*: خطا ({str(e)[:80]})")

    print("در حال ارسال به تلگرام...", flush=True)
    send_telegram("\n".join(lines))
    print("پایان کار با موفقیت.", flush=True)


if __name__ == "__main__":
    run_analysis()
