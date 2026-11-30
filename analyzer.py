import os
import time
import requests
import pandas as pd
import pandas_ta as ta

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# لیست نمادهای نوبیتکس (تومانی: ...IRT)
SYMBOLS = ["BTCIRT", "ETHIRT", "USDTIRT", "SOLIRT", "TONIRT"]

# بازه زمانی: مثلاً ۳۰ روز اخیر (به ثانیه Unix)
TO_TS = int(time.time())
FROM_TS = TO_TS - (30 * 24 * 60 * 60)
RESOLUTION = "60"  # کندل ۶۰ دقیقه‌ای (می‌توانید "1D" برای روزانه هم بگذارید)


def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
        timeout=15,
    )
    resp.raise_for_status()


def fetch_nobitex_history(symbol: str) -> pd.DataFrame | None:
    url = "https://api.nobitex.ir/market/udf/history"
    params = {
        "symbol": symbol,
        "resolution": RESOLUTION,
        "from": FROM_TS,
        "to": TO_TS,
    }
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    if data.get("s") != "ok" or not data.get("c"):
        return None

    df = pd.DataFrame({
        "time": data["t"],
        "open": data["o"],
        "high": data["h"],
        "low": data["l"],
        "close": data["c"],
        "volume": data.get("v", [0] * len(data["c"])),
    })
    return df


def run_analysis():
    print("شروع تحلیل نوبیتکس...", flush=True)
    lines = [f"📊 *گزارش تحلیل نوبیتکس (تایم‌فریم {RESOLUTION})*\n"]

    for sym in SYMBOLS:
        print(f"در حال دریافت دیتای {sym}...", flush=True)
        try:
            df = fetch_nobitex_history(sym)
            if df is None or len(df) < 25:
                lines.append(f"• *{sym}*: دیتای کافی یافت نشد")
                continue

            df["close"] = pd.to_numeric(df["close"], errors="coerce")
            df = df.dropna(subset=["close"]).copy()

            df["RSI"] = ta.rsi(df["close"], length=14)
            df["EMA_20"] = ta.ema(df["close"], length=20)

            last = df.iloc[-1]
            prev = df.iloc[-2]

            last_price = float(last["close"])
            prev_price = float(prev["close"])
            chg = ((last_price - prev_price) / prev_price) * 100 if prev_price else 0.0

            rsi_val = float(last["RSI"]) if pd.notna(last["RSI"]) else 0.0
            ema_val = float(last["EMA_20"]) if pd.notna(last["EMA_20"]) else last_price

            if rsi_val < 30:
                tag = "🟢 اشباع فروش"
            elif rsi_val > 70:
                tag = "🔴 اشباع خرید"
            elif last_price > ema_val:
                tag = "📈 بالای EMA20"
            else:
                tag = "⚪ زیر EMA20"

            lines.append(
                f"• *{sym}* | قیمت: `{int(last_price):,}` ({chg:+.1f}%) | RSI: `{rsi_val:.1f}` | {tag}"
            )
            print(f"تحلیل {sym} انجام شد.", flush=True)

        except Exception as e:
            print(f"خطا در {sym}: {e}", flush=True)
            lines.append(f"• *{sym}*: خطا ({e})")

    print("در حال ارسال به تلگرام...", flush=True)
    send_telegram("\n".join(lines))
    print("پایان کار با موفقیت.", flush=True)


if __name__ == "__main__":
    run_analysis()
