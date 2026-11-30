import inspect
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


def _kind_from_annotation(annotation: Any, name: str) -> str:
    if annotation is str or (isinstance(annotation, str) and annotation == "str"):
        return "str"
    if annotation is int or (isinstance(annotation, str) and annotation == "int"):
        return "int"
    if annotation is bool or (isinstance(annotation, str) and annotation == "bool"):
        return "bool"
    if annotation is float or (isinstance(annotation, str) and annotation == "float"):
        return "float"

    str_fields = {
        "symbol",
        "name",
        "industry",
        "market_segment",
        "status",
        "queue_type",
    }
    int_fields = {
        "volume",
        "avg_volume_30d",
        "trades_count",
    }
    bool_fields = {
        "codal_risk_flag",
    }
    if name in str_fields:
        return "str"
    if name in int_fields:
        return "int"
    if name in bool_fields:
        return "bool"
    return "float"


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
            "last_price": 24850,
            "close_price": 24720,
            "prev_close_price": 24100,
            "volume": 142_000_000,
            "avg_volume_30d": 95_000_000,
            "value_irr": 3_528_700_000_000,
            "trades_count": 4820,
            "rsi_14": 57.4,
            "ema_20": 23950,
            "ema_50": 22800,
            "sma_200": 20900,
            "macd_hist": 185.0,
            "support_level": 23200,
            "resistance_level": 25600,
            "pe_ratio": 6.4,
            "industry_avg_pe": 7.8,
            "eps_ttm": 3880,
            "monthly_sales_growth_pct": 21.5,
            "net_margin_pct": 24.2,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 485_000_000,
            "sell_per_capita_irr": 310_000_000,
            "buyer_power": 1.56,
            "smart_money_flow_irr": 640_000_000_000,
            "queue_type": "BUY_QUEUE",
            "queue_value_irr": 190_000_000_000,
        },
        {
            "symbol": "فملی",
            "name": "ملی صنایع مس ایران",
            "industry": "فلزات اساسی",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 31400,
            "close_price": 31150,
            "prev_close_price": 30400,
            "volume": 165_000_000,
            "avg_volume_30d": 110_000_000,
            "value_irr": 5_181_000_000_000,
            "trades_count": 5410,
            "rsi_14": 61.0,
            "ema_20": 30200,
            "ema_50": 28900,
            "sma_200": 26500,
            "macd_hist": 210.0,
            "support_level": 29800,
            "resistance_level": 32500,
            "pe_ratio": 7.4,
            "industry_avg_pe": 7.8,
            "eps_ttm": 4240,
            "monthly_sales_growth_pct": 24.0,
            "net_margin_pct": 28.5,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 520_000_000,
            "sell_per_capita_irr": 330_000_000,
            "buyer_power": 1.58,
            "smart_money_flow_irr": 710_000_000_000,
            "queue_type": "BUY_QUEUE",
            "queue_value_irr": 240_000_000_000,
        },
        {
            "symbol": "خودرو",
            "name": "ایران خودرو",
            "industry": "خودرو و ساخت قطعات",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 3620,
            "close_price": 3590,
            "prev_close_price": 3540,
            "volume": 310_000_000,
            "avg_volume_30d": 240_000_000,
            "value_irr": 1_122_200_000_000,
            "trades_count": 6310,
            "rsi_14": 62.1,
            "ema_20": 3480,
            "ema_50": 3310,
            "sma_200": 3050,
            "macd_hist": 42.0,
            "support_level": 3380,
            "resistance_level": 3780,
            "pe_ratio": 19.5,
            "industry_avg_pe": 14.2,
            "eps_ttm": 185,
            "monthly_sales_growth_pct": 9.2,
            "net_margin_pct": 4.1,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 390_000_000,
            "sell_per_capita_irr": 295_000_000,
            "buyer_power": 1.32,
            "smart_money_flow_irr": 210_000_000_000,
            "queue_type": "NONE",
            "queue_value_irr": 0,
        },
        {
            "symbol": "شستا",
            "name": "سرمایه‌گذاری تامین اجتماعی",
            "industry": "چندرشته‌ای صنعتی",
            "market_segment": "بورس",
            "status": "مجاز",
            "last_price": 14120,
            "close_price": 14050,
            "prev_close_price": 14480,
            "volume": 88_000_000,
            "avg_volume_30d": 115_000_000,
            "value_irr": 1_242_560_000_000,
            "trades_count": 2940,
            "rsi_14": 38.2,
            "ema_20": 14620,
            "ema_50": 15100,
            "sma_200": 14850,
            "macd_hist": -95.0,
            "support_level": 13650,
            "resistance_level": 14900,
            "pe_ratio": 5.9,
            "industry_avg_pe": 7.4,
            "eps_ttm": 2390,
            "monthly_sales_growth_pct": 14.0,
            "net_margin_pct": 29.5,
            "codal_risk_flag": False,
            "buy_per_capita_irr": 220_000_000,
            "sell_per_capita_irr": 340_000_000,
            "buyer_power": 0.65,
            "smart_money_flow_irr": -380_000_000_000,
            "queue_type": "NONE",
            "queue_value_irr": 0,
        },
    ]


ALIAS_MAP: Dict[str, List[str]] = {
    "symbol": ["symbol", "ticker"],
    "name": ["name", "title", "company_name"],
    "industry": ["industry", "sector", "group_name"],
    "last_price": ["last_price", "price", "close", "close_price"],
    "close_price": ["close_price", "close", "last_price"],
    "prev_close_price": ["prev_close_price", "yesterday_price", "prev_close"],
    "ema_20": ["ema_20", "sma_20", "ma_20", "ma20"],
    "ema_50": ["ema_50", "sma_50", "ma_50", "ma50"],
    "rsi_14": ["rsi_14", "rsi", "rsi14"],
    "macd_hist": ["macd_hist", "macd", "macd_histogram"],
    "smart_money_flow_irr": ["smart_money_flow_irr", "net_money_flow", "real_buy_value"],
    "value_irr": ["value_irr", "trade_value", "value"],
    "pe_ratio": ["pe_ratio", "pe", "p_e"],
    "monthly_sales_growth_pct": ["monthly_sales_growth_pct", "eps_growth", "growth"],
}


def _pick_alias_value(row: Dict[str, Any], param_name: str) -> Any:
    if param_name in row:
        return row[param_name]
    for group in ALIAS_MAP.values():
        if param_name in group:
            for candidate in group:
                if candidate in row:
                    return row[candidate]
    return None


def records_to_symbol_inputs(records: List[Dict[str, Any]]) -> List[SymbolInput]:
    sig = inspect.signature(SymbolInput.__init__)
    inputs: List[SymbolInput] = []

    for row in records:
        symbol = str(row.get("symbol") or row.get("ticker") or "").strip()
        if not symbol:
            continue

        kwargs: Dict[str, Any] = {}
        for name, param in sig.parameters.items():
            if name == "self":
                continue

            kind = _kind_from_annotation(param.annotation, name)
            raw_val = _pick_alias_value(row, name)

            if raw_val is None:
                if param.default is not inspect.Parameter.empty:
                    kwargs[name] = param.default
                elif kind == "str":
                    if name == "name":
                        kwargs[name] = symbol
                    elif name == "status":
                        kwargs[name] = "مجاز"
                    elif name == "market_segment":
                        kwargs[name] = "بورس"
                    elif name == "queue_type":
                        kwargs[name] = "NONE"
                    else:
                        kwargs[name] = "سایر صنایع"
                elif kind == "int":
                    kwargs[name] = 0
                elif kind == "bool":
                    kwargs[name] = False
                else:
                    kwargs[name] = 50.0 if "rsi" in name else 0.0
                continue

            if kind == "str":
                kwargs[name] = str(raw_val).strip()
            elif kind == "int":
                kwargs[name] = int(_to_float(raw_val, 0.0))
            elif kind == "bool":
                kwargs[name] = bool(raw_val)
            else:
                kwargs[name] = _to_float(raw_val, 0.0)

        inputs.append(SymbolInput(**kwargs))

    return inputs


def main() -> None:
    records = fetch_raw_market_records()
    universe = records_to_symbol_inputs(records)
    result = export_market_batch_json(universe=universe, output_path="market_data.json")
    print(f"Exported {result.get('returned_count', 0)} symbols to market_data.json")


if __name__ == "__main__":
    main()
