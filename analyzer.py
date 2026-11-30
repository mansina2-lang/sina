import os
import requests
import finpy_tse as fpy
import pandas_ta as ta

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
SYMBOLS = ["فولاد", "خودرو", "شستا", "فملی", "وبملت"]

def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=20)

def run_analysis():
    lines = ["📊 *گزارش تحلیل بورس ایران*\n"]
    for sym in SYMBOLS:
        try:
            df = fpy.Get_Price_History(
                stock=sym,
                start_date="1402-01-01",
                end_date="1405-12-29",
                ignore_date=False,
                adjust_price=True,
                show_weekday=False,
                double_date=True,
            )
            if df is None or df.empty:
                lines.append(f"• *{sym}*: دیتایی یافت نشد")
                continue

            df = df.tail(100).copy()
            df["RSI"] = ta.rsi(df["Adj Close"], length=14)
            df["EMA_20"] = ta.ema(df["Adj Close"], length=20)
            last = df.iloc[-1]
            prev = df.iloc[-2]
            chg = ((last["Adj Close"] - prev["Adj Close"]) / prev["Adj Close"]) * 100

            if last["RSI"] < 30:
                tag = "🟢 اشباع فروش"
            elif last["RSI"] > 70:
                tag = "🔴 اشباع خرید"
            elif last["Adj Close"] > last["EMA_20"]:
                tag = "📈 بالای EMA20"
            else:
                tag = "⚪ زیر EMA20"

            lines.append(
                f"• *{sym}* | قیمت: `{int(last['Adj Close']):,}` ({chg:+.1f}%) | RSI: `{last['RSI']:.1f}` | {tag}"
            )
        except Exception as e:
            lines.append(f"• *{sym}*: خطا ({e})")

    send_telegram("\n".join(lines))

if __name__ == "__main__":
    run_analysis()
