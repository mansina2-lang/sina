import json
import os
from typing import Any, Dict, List
from urllib.request import Request, urlopen

from backend_api import SymbolInput, export_market_batch_json


def _to_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = str(value).replace(",", "").replace("٬", "").strip()
    if not cleaned:
        return default
    try:
        return float(cleaned)
    except ValueError:
        return default


def fetch_raw_market_records() -> List[Dict[str, Any]]:
    """
    اگر متغیر محیطی MARKET_DATA_URL تنظیم شده باشد، دیتای واقعی بازار (JSON) را می‌گیرد.
    در غیر این صورت از لیست گسترده‌تری از نمادها برای تولید market_data.json استفاده می‌کند.
    """
    url = os.getenv("MARKET_DATA_URL", "").strip()
    if url:
        req = Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (IranBourseAnalyzer/1.0)",
                "Accept": "application/json",
            },
        )
        with urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            for key in ("items", "symbols", "data", "results"):
                if isinstance(payload.get(key), list):
                    return payload[key]

    return [
        {
            "symbol": "فولاد",
            "name": "مبارکه اصفهان",
            "industry": "فلزات اساسی",
            "last_price": 24850,
            "sma_20": 23900,
            "sma_50": 22750,
            "rsi_14": 57.4,
            "macd_hist": 140.0,
            "real_buy_value": 950_000_000_000,
            "real_sell_value": 420_000_000_000,
            "queue_buy_value": 310_000_000_000,
            "queue_sell_value": 15_000_000_000,
            "trade_value": 1_850_000_000_000,
            "avg_trade_value_20d": 1_200_000_000_000,
            "pe": 6.8,
            "ps": 1.6,
            "roe": 34.0,
            "eps_growth": 28.0,
        },
        {
            "symbol": "فملی",
            "name": "ملی صنایع مس ایران",
            "industry": "فلزات اساسی",
            "last_price": 31400,
            "sma_20": 30200,
            "sma_50": 28900,
            "rsi_14": 61.0,
            "macd_hist": 210.0,
            "real_buy_value": 1_120_000_000_000,
            "real_sell_value": 510_000_000_000,
            "queue_buy_value": 280_000_000_000,
            "queue_sell_value": 10_000_000_000,
            "trade_value": 2_100_000_000_000,
            "avg_trade_value_20d": 1_450_000_000_000,
            "pe": 7.4,
            "ps": 2.1,
            "roe": 37.0,
            "eps_growth": 31.0,
        },
        {
            "symbol": "خودرو",
            "name": "ایران خودرو",
            "industry": "خودرو و ساخت قطعات",
            "last_price": 3620,
            "sma_20": 3480,
            "sma_50": 3390,
            "rsi_14": 62.1,
            "macd_hist": 22.0,
            "real_buy_value": 640_000_000_000,
            "real_sell_value": 390_000_000_000,
            "queue_buy_value": 140_000_000_000,
            "queue_sell_value": 25_000_000_000,
            "trade_value": 1_420_000_000_000,
            "avg_trade_value_20d": 1_050_000_000_000,
            "pe": 14.5,
            "ps": 0.9,
            "roe": 16.0,
            "eps_growth": 12.0,
        },
        {
            "symbol": "شستا",
            "name": "سرمایه‌گذاری تامین اجتماعی",
            "industry": "چندرشته‌ای صنعتی",
            "last_price": 14100,
            "sma_20": 14450,
            "sma_50": 14900,
            "rsi_14": 38.2,
            "macd_hist": -65.0,
            "real_buy_value": 260_000_000_000,
            "real_sell_value": 540_000_000_000,
            "queue_buy_value": 20_000_000_000,
            "queue_sell_value": 180_000_000_000,
            "trade_value": 890_000_000_000,
            "avg_trade_value_20d": 950_000_000_000,
            "pe": 5.2,
            "ps": 1.1,
            "roe": 29.0,
            "eps_growth": 24.0,
        },
        {
            "symbol": "شپنا",
            "name": "پالایش نفت اصفهان",
            "industry": "فراورده‌های نفتی",
            "last_price": 5280,
            "sma_20": 5120,
            "sma_50": 4950,
            "rsi_14": 58.6,
            "macd_hist": 38.0,
            "real_buy_value": 720_000_000_000,
            "real_sell_value": 340_000_000_000,
            "queue_buy_value": 190_000_000_000,
            "queue_sell_value": 12_000_000_000,
            "trade_value": 1_150_000_000_000,
            "avg_trade_value_20d": 880_000_000_000,
            "pe": 6.1,
            "ps": 0.7,
            "roe": 31.0,
            "eps_growth": 22.0,
        },
        {
            "symbol": "وتجارت",
            "name": "بانک تجارت",
            "industry": "بانک‌ها و موسسات اعتباری",
            "last_price": 2410,
            "sma_20": 2330,
            "sma_50": 2210,
            "rsi_14": 59.8,
            "macd_hist": 18.0,
            "real_buy_value": 580_000_000_000,
            "real_sell_value": 270_000_000_000,
            "queue_buy_value": 165_000_000_000,
            "queue_sell_value": 8_000_000_000,
            "trade_value": 980_000_000_000,
            "avg_trade_value_20d": 740_000_000_000,
            "pe": 5.8,
            "ps": 1.3,
            "roe": 26.0,
            "eps_growth": 25.0,
        },
        {
            "symbol": "خساپا",
            "name": "سایپا",
            "industry": "خودرو و ساخت قطعات",
            "last_price": 2790,
            "sma_20": 2860,
            "sma_50": 2920,
            "rsi_14": 43.5,
            "macd_hist": -15.0,
            "real_buy_value": 210_000_000_000,
            "real_sell_value": 410_000_000_000,
            "queue_buy_value": 15_000_000_000,
            "queue_sell_value": 120_000_000_000,
            "trade_value": 670_000_000_000,
            "avg_trade_value_20d": 790_000_000_000,
            "pe": 16.2,
            "ps": 0.8,
            "roe": 11.0,
            "eps_growth": 6.0,
        },
        {
            "symbol": "فارس",
            "name": "صنایع پتروشیمی خلیج فارس",
            "industry": "محصولات شیمیایی",
            "last_price": 6890,
            "sma_20": 6740,
            "sma_50": 6520,
            "rsi_14": 56.9,
            "macd_hist": 52.0,
            "real_buy_value": 810_000_000_000,
            "real_sell_value": 430_000_000_000,
            "queue_buy_value": 210_000_000_000,
            "queue_sell_value": 18_000_000_000,
            "trade_value": 1_310_000_000_000,
            "avg_trade_value_20d": 990_000_000_000,
            "pe": 6.5,
            "ps": 1.8,
            "roe": 32.0,
            "eps_growth": 19.0,
        },
    ]


def records_to_symbol_inputs(records: List[Dict[str, Any]]) -> List[SymbolInput]:
    inputs: List[SymbolInput] = []
    for row in records:
        symbol = str(row.get("symbol") or row.get("ticker") or "").strip()
        if not symbol:
            continue
        inputs.append(
            SymbolInput(
                symbol=symbol,
                name=str(row.get("name") or symbol).strip(),
                industry=str(row.get("industry") or "سایر صنایع").strip(),
                last_price=_to_float(row.get("last_price"), 0.0),
                sma_20=_to_float(row.get("sma_20"), 0.0),
                sma_50=_to_float(row.get("sma_50"), 0.0),
                rsi_14=_to_float(row.get("rsi_14"), 50.0),
                macd_hist=_to_float(row.get("macd_hist"), 0.0),
                real_buy_value=_to_float(row.get("real_buy_value"), 0.0),
                real_sell_value=_to_float(row.get("real_sell_value"), 0.0),
                queue_buy_value=_to_float(row.get("queue_buy_value"), 0.0),
                queue_sell_value=_to_float(row.get("queue_sell_value"), 0.0),
                trade_value=_to_float(row.get("trade_value"), 0.0),
                avg_trade_value_20d=_to_float(row.get("avg_trade_value_20d"), 0.0),
                pe=_to_float(row.get("pe"), 10.0),
                ps=_to_float(row.get("ps"), 2.0),
                roe=_to_float(row.get("roe"), 15.0),
                eps_growth=_to_float(row.get("eps_growth"), 10.0),
            )
        )
    return inputs


def main() -> None:
    records = fetch_raw_market_records()
    universe = records_to_symbol_inputs(records)
    result = export_market_batch_json(universe=universe, output_path="market_data.json")
    print(f"Exported {result.get('count', 0)} symbols to market_data.json")


if __name__ == "__main__":
    main()
