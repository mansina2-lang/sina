import inspect
import json
import os
from typing import Any, Callable, Dict, List
from urllib.request import Request, urlopen

import backend_api
from backend_api import SymbolInput, export_market_batch_json


def _patch_evaluate_symbol_weights() -> None:
    fn: Callable[..., Any] | None = getattr(backend_api, "evaluate_symbol", None)
    if not callable(fn):
        return
    sig = inspect.signature(fn)
    accepts_var_kw = any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
    )
    if "weights" in sig.parameters or accepts_var_kw:
        return

    def _wrapped_evaluate_symbol(*args: Any, **kwargs: Any) -> Any:
        kwargs.pop("weights", None)
        return fn(*args, **kwargs)

    setattr(backend_api, "evaluate_symbol", _wrapped_evaluate_symbol)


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
            "last_price": 24850,
            "price": 24850,
            "sma_20": 23900,
            "ma_20": 23900,
            "ma20": 23900,
            "sma_50": 22750,
            "ma_50": 22750,
            "ma50": 22750,
            "rsi_14": 57.4,
            "rsi": 57.4,
            "macd_hist": 140.0,
            "macd": 140.0,
            "real_buy_value": 950_000_000_000,
            "real_sell_value": 420_000_000_000,
            "queue_buy_value": 310_000_000_000,
            "queue_sell_value": 15_000_000_000,
            "trade_value": 1_850_000_000_000,
            "avg_trade_value_20d": 1_200_000_000_000,
            "pe": 6.8,
            "p_e": 6.8,
            "ps": 1.6,
            "p_s": 1.6,
            "roe": 34.0,
            "eps_growth": 28.0,
        },
        {
            "symbol": "فملی",
            "name": "ملی صنایع مس ایران",
            "industry": "فلزات اساسی",
            "last_price": 31400,
            "price": 31400,
            "sma_20": 30200,
            "ma_20": 30200,
            "ma20": 30200,
            "sma_50": 28900,
            "ma_50": 28900,
            "ma50": 28900,
            "rsi_14": 61.0,
            "rsi": 61.0,
            "macd_hist": 210.0,
            "macd": 210.0,
            "real_buy_value": 1_120_000_000_000,
            "real_sell_value": 510_000_000_000,
            "queue_buy_value": 280_000_000_000,
            "queue_sell_value": 10_000_000_000,
            "trade_value": 2_100_000_000_000,
            "avg_trade_value_20d": 1_450_000_000_000,
            "pe": 7.4,
            "p_e": 7.4,
            "ps": 2.1,
            "p_s": 2.1,
            "roe": 37.0,
            "eps_growth": 31.0,
        },
        {
            "symbol": "خودرو",
            "name": "ایران خودرو",
            "industry": "خودرو و ساخت قطعات",
            "last_price": 3620,
            "price": 3620,
            "sma_20": 3480,
            "ma_20": 3480,
            "ma20": 3480,
            "sma_50": 3390,
            "ma_50": 3390,
            "ma50": 3390,
            "rsi_14": 62.1,
            "rsi": 62.1,
            "macd_hist": 22.0,
            "macd": 22.0,
            "real_buy_value": 640_000_000_000,
            "real_sell_value": 390_000_000_000,
            "queue_buy_value": 140_000_000_000,
            "queue_sell_value": 25_000_000_000,
            "trade_value": 1_420_000_000_000,
            "avg_trade_value_20d": 1_050_000_000_000,
            "pe": 14.5,
            "p_e": 14.5,
            "ps": 0.9,
            "p_s": 0.9,
            "roe": 16.0,
            "eps_growth": 12.0,
        },
        {
            "symbol": "شستا",
            "name": "سرمایه‌گذاری تامین اجتماعی",
            "industry": "چندرشته‌ای صنعتی",
            "last_price": 14100,
            "price": 14100,
            "sma_20": 14450,
            "ma_20": 14450,
            "ma20": 14450,
            "sma_50": 14900,
            "ma_50": 14900,
            "ma50": 14900,
            "rsi_14": 38.2,
            "rsi": 38.2,
            "macd_hist": -65.0,
            "macd": -65.0,
            "real_buy_value": 260_000_000_000,
            "real_sell_value": 540_000_000_000,
            "queue_buy_value": 20_000_000_000,
            "queue_sell_value": 180_000_000_000,
            "trade_value": 890_000_000_000,
            "avg_trade_value_20d": 950_000_000_000,
            "pe": 5.2,
            "p_e": 5.2,
            "ps": 1.1,
            "p_s": 1.1,
            "roe": 29.0,
            "eps_growth": 24.0,
        },
    ]


ALIAS_MAP: Dict[str, List[str]] = {
    "symbol": ["symbol", "ticker"],
    "name": ["name", "title", "company_name"],
    "industry": ["industry", "sector", "group_name"],
    "last_price": ["last_price", "price", "close", "close_price"],
    "sma_20": ["sma_20", "ma_20", "ma20", "sma20"],
    "sma_50": ["sma_50", "ma_50", "ma50", "sma50"],
    "rsi_14": ["rsi_14", "rsi", "rsi14"],
    "macd_hist": ["macd_hist", "macd", "macd_histogram"],
    "real_buy_value": ["real_buy_value", "buy_value_real", "individual_buy_value"],
    "real_sell_value": ["real_sell_value", "sell_value_real", "individual_sell_value"],
    "queue_buy_value": ["queue_buy_value", "buy_queue_value"],
    "queue_sell_value": ["queue_sell_value", "sell_queue_value"],
    "trade_value": ["trade_value", "value", "turnover"],
    "avg_trade_value_20d": ["avg_trade_value_20d", "avg_value_20d", "avg_trade_value"],
    "pe": ["pe", "p_e"],
    "ps": ["ps", "p_s"],
    "roe": ["roe"],
    "eps_growth": ["eps_growth", "growth"],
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

            raw_val = _pick_alias_value(row, name)
            annotation = param.annotation

            if raw_val is None:
                if param.default is not inspect.Parameter.empty:
                    kwargs[name] = param.default
                elif annotation is str:
                    kwargs[name] = symbol if name == "name" else "سایر صنایع"
                elif annotation is int:
                    kwargs[name] = 0
                elif annotation is float:
                    kwargs[name] = 50.0 if "rsi" in name else 0.0
                elif annotation is bool:
                    kwargs[name] = False
                else:
                    kwargs[name] = 0.0
                continue

            if annotation is str:
                kwargs[name] = str(raw_val).strip()
            elif annotation is int:
                kwargs[name] = int(_to_float(raw_val, 0.0))
            elif annotation is bool:
                kwargs[name] = bool(raw_val)
            else:
                kwargs[name] = _to_float(raw_val, 0.0)

        inputs.append(SymbolInput(**kwargs))

    return inputs


def main() -> None:
    _patch_evaluate_symbol_weights()
    records = fetch_raw_market_records()
    universe = records_to_symbol_inputs(records)
    result = export_market_batch_json(universe=universe, output_path="market_data.json")
    print(f"Exported {result.get('count', 0)} symbols to market_data.json")


if __name__ == "__main__":
    main()
