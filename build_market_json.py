import json
import os
from typing import Any, Dict, List
from urllib.request import Request, urlopen

from backend_api import SymbolInput, export_market_batch_json

STR_FIELDS = {
    "symbol",
    "name",
    "industry",
    "market_segment",
    "status",
    "queue_type",
}

INT_FIELDS = {
    "volume",
    "avg_volume_30d",
    "trades_count",
}

BOOL_FIELDS = {
    "codal_risk_flag",
}

FLOAT_FIELDS = {
    "last_price",
    "close_price",
    "prev_close_price",
    "value_irr",
    "rsi_14",
    "ema_20",
    "ema_50",
    "sma_200",
    "macd_hist",
    "support_level",
    "resistance_level",
    "pe_ratio",
    "industry_avg_pe",
    "eps_ttm",
    "monthly_sales_growth_pct",
    "net_margin_pct",
    "buy_per_capita_irr",
    "sell_per_capita_irr",
    "buyer_power",
    "smart_money_flow_irr",
    "queue_value_irr",
}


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
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 24850.0,
            "close_price": 24720.0,
            "prev_close_price": 24100.0,
            "volume": 142000000,
            "avg_volume_30d": 95000000,
            "value_irr": 3528700000000.0,
            "trades_count": 4820,
            "rsi_14": 57.4,
            "ema_20": 23950.0,
            "ema_50": 22800.0,
            "sma_200": 20900.0,
            "macd_hist": 185.0,
            "support_level": 23200.0,
            "resistance_level": 25600.0,
            "pe_ratio": 6.4,
            "industry_avg_pe": 7.8,
            "eps_ttm": 3880.0,
            "monthly_sales_growth_pct": 21.5,
            "net_margin_pct": 24.2,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 485000000.0,
            "sell_per_capita_irr": 310000000.0,
            "buyer_power": 1.56,
            "smart_money_flow_irr": 640000000000.0,
            "queue_type": "BUY_QUEUE",
            "queue_value_irr": 190000000000.0,
        },
        {
            "symbol": "فملی",
            "name": "ملی صنایع مس ایران",
            "industry": "فلزات اساسی",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 31400.0,
            "close_price": 31150.0,
            "prev_close_price": 30400.0,
            "volume": 165000000,
            "avg_volume_30d": 110000000,
            "value_irr": 5181000000000.0,
            "trades_count": 5410,
            "rsi_14": 61.0,
            "ema_20": 30200.0,
            "ema_50": 28900.0,
            "sma_200": 26500.0,
            "macd_hist": 210.0,
            "support_level": 29800.0,
            "resistance_level": 32500.0,
            "pe_ratio": 7.4,
            "industry_avg_pe": 7.8,
            "eps_ttm": 4240.0,
            "monthly_sales_growth_pct": 24.0,
            "net_margin_pct": 28.5,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 520000000.0,
            "sell_per_capita_irr": 330000000.0,
            "buyer_power": 1.58,
            "smart_money_flow_irr": 710000000000.0,
            "queue_type": "BUY_QUEUE",
            "queue_value_irr": 240000000000.0,
        },
        {
            "symbol": "خودرو",
            "name": "ایران خودرو",
            "industry": "خودرو و ساخت قطعات",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 3620.0,
            "close_price": 3590.0,
            "prev_close_price": 3540.0,
            "volume": 310000000,
            "avg_volume_30d": 240000000,
            "value_irr": 1122200000000.0,
            "trades_count": 6310,
            "rsi_14": 62.1,
            "ema_20": 3480.0,
            "ema_50": 3310.0,
            "sma_200": 3050.0,
            "macd_hist": 42.0,
            "support_level": 3380.0,
            "resistance_level": 3780.0,
            "pe_ratio": 19.5,
            "industry_avg_pe": 14.2,
            "eps_ttm": 185.0,
            "monthly_sales_growth_pct": 9.2,
            "net_margin_pct": 4.1,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 390000000.0,
            "sell_per_capita_irr": 295000000.0,
            "buyer_power": 1.32,
            "smart_money_flow_irr": 210000000000.0,
            "queue_type": "NONE",
            "queue_value_irr": 0.0,
        },
        {
            "symbol": "شستا",
            "name": "سرمایه‌گذاری تامین اجتماعی",
            "industry": "چندرشته‌ای صنعتی",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 14120.0,
            "close_price": 14050.0,
            "prev_close_price": 14480.0,
            "volume": 88000000,
            "avg_volume_30d": 115000000,
            "value_irr": 1242560000000.0,
            "trades_count": 2940,
            "rsi_14": 38.2,
            "ema_20": 14620.0,
            "ema_50": 15100.0,
            "sma_200": 14850.0,
            "macd_hist": -95.0,
            "support_level": 13650.0,
            "resistance_level": 14900.0,
            "pe_ratio": 5.9,
            "industry_avg_pe": 7.4,
            "eps_ttm": 2390.0,
            "monthly_sales_growth_pct": 14.0,
            "net_margin_pct": 29.5,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 220000000.0,
            "sell_per_capita_irr": 340000000.0,
            "buyer_power": 0.65,
            "smart_money_flow_irr": -380000000000.0,
            "queue_type": "NONE",
            "queue_value_irr": 0.0,
        },
    ]


def _build_one_symbol(row: Dict[str, Any]) -> SymbolInput:
    symbol = str(row.get("symbol") or "").strip()
    return SymbolInput(
        symbol=symbol,
        name=str(row.get("name") or symbol).strip(),
        industry=str(row.get("industry") or "سایر صنایع").strip(),
        market_segment=str(row.get("market_segment") or "بورس").strip(),
        status=str(row.get("status") or "مجاز").strip(),
        last_price=_to_float(row.get("last_price"), 0.0),
        close_price=_to_float(row.get("close_price"), _to_float(row.get("last_price"), 0.0)),
        prev_close_price=_to_float(row.get("prev_close_price"), _to_float(row.get("last_price"), 0.0)),
        volume=int(_to_float(row.get("volume"), 0.0)),
        avg_volume_30d=int(_to_float(row.get("avg_volume_30d"), 0.0)),
        value_irr=_to_float(row.get("value_irr"), 0.0),
        trades_count=int(_to_float(row.get("trades_count"), 0.0)),
        rsi_14=_to_float(row.get("rsi_14"), 50.0),
        ema_20=_to_float(row.get("ema_20"), 0.0),
        ema_50=_to_float(row.get("ema_50"), 0.0),
        sma_200=_to_float(row.get("sma_200"), 0.0),
        macd_hist=_to_float(row.get("macd_hist"), 0.0),
        support_level=_to_float(row.get("support_level"), 0.0),
        resistance_level=_to_float(row.get("resistance_level"), 0.0),
        pe_ratio=_to_float(row.get("pe_ratio"), 0.0),
        industry_avg_pe=_to_float(row.get("industry_avg_pe"), 0.0),
        eps_ttm=_to_float(row.get("eps_ttm"), 0.0),
        monthly_sales_growth_pct=_to_float(row.get("monthly_sales_growth_pct"), 0.0),
        net_margin_pct=_to_float(row.get("net_margin_pct"), 0.0),
        codal_risk_flag=bool(row.get("codal_risk_flag", False)),
        buy_per_capita_irr=_to_float(row.get("buy_per_capita_irr"), 0.0),
        sell_per_capita_irr=_to_float(row.get("sell_per_capita_irr"), 0.0),
        buyer_power=_to_float(row.get("buyer_power"), 1.0),
        smart_money_flow_irr=_to_float(row.get("smart_money_flow_irr"), 0.0),
        queue_type=str(row.get("queue_type") or "NONE").strip(),
        queue_value_irr=_to_float(row.get("queue_value_irr"), 0.0),
    )


def records_to_symbol_inputs(records: List[Dict[str, Any]]) -> List[SymbolInput]:
    inputs: List[SymbolInput] = []
    for row in records:
        item = _build_one_symbol(row)
        if item.symbol:
            inputs.append(item)
    return inputs


def main() -> None:
    records = fetch_raw_market_records()
    universe = records_to_symbol_inputs(records)
    result = export_market_batch_json(universe=universe, output_path="market_data.json")
    print(f"Exported {result.get('returned_count', 0)} symbols to market_data.json")


if __name__ == "__main__":
    main()
