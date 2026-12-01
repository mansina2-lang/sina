import json
import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from urllib.request import Request, urlopen

from backend_api import SymbolInput, evaluate_symbol


def _to_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = str(value).replace(",", "").replace("٬", "").replace(" ", "").strip()
    if not cleaned:
        return default
    try:
        return float(cleaned)
    except ValueError:
        return default


def _pick_first(row: Dict[str, Any], keys: List[str], default: Any = None) -> Any:
    for k in keys:
        if k in row and row[k] is not None and str(row[k]).strip() != "":
            return row[k]
    return default


def _append_key_if_needed(url: str, api_key: str) -> str:
    if not api_key:
        return url
    parsed = urlparse(url)
    query_pairs = dict(parse_qsl(parsed.query))
    if "key" not in query_pairs and "api_key" not in query_pairs and "token" not in query_pairs:
        query_pairs["key"] = api_key
    new_query = urlencode(query_pairs)
    return urlunparse(parsed._replace(query=new_query))


def _fetch_from_proxy_service() -> List[Dict[str, Any]]:
    raw_url = os.getenv("MARKET_DATA_URL", "").strip()
    api_key = os.getenv("MARKET_API_KEY", "").strip()
    if not raw_url:
        return []

    target_url = _append_key_if_needed(raw_url, api_key)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
        headers["X-API-Key"] = api_key

    try:
        req = Request(target_url, headers=headers)
        with urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="ignore"))

        if isinstance(payload, list) and payload:
            return [r for r in payload if isinstance(r, dict)]

        if isinstance(payload, dict):
            for key in ("items", "symbols", "data", "results", "market_watch"):
                val = payload.get(key)
                if isinstance(val, list) and val:
                    return [r for r in val if isinstance(r, dict)]
                if isinstance(val, dict):
                    rows = [v for v in val.values() if isinstance(v, dict)]
                    if rows:
                        return rows
    except Exception as exc:
        print(f"Proxy service fetch failed ({raw_url}): {exc}")

    return []
def _fallback_symbols() -> List[Dict[str, Any]]:
    base_rows = [
        ("فولاد", "مبارکه اصفهان", "فلزات اساسی", 24850.0, 24100.0, 142_000_000, 57.4, 640_000_000_000.0),
        ("فملی", "ملی صنایع مس ایران", "فلزات اساسی", 31400.0, 30400.0, 165_000_000, 61.0, 710_000_000_000.0),
        ("خودرو", "ایران خودرو", "خودرو و ساخت قطعات", 3620.0, 3540.0, 310_000_000, 62.1, 210_000_000_000.0),
        ("شستا", "سرمایه‌گذاری تامین اجتماعی", "چندرشته‌ای صنعتی", 14120.0, 14480.0, 88_000_000, 38.2, -380_000_000_000.0),
    ]

    records: List[Dict[str, Any]] = []
    for sym, name, ind, last_p, prev_p, vol, rsi, flow in base_rows:
        records.append(
            {
                "symbol": sym,
                "name": name,
                "industry": ind,
                "market_segment": "بورس",
                "status": "مجاز",
                "last_price": last_p,
                "close_price": last_p,
                "prev_close_price": prev_p,
                "volume": vol,
                "avg_volume_30d": int(vol * 0.9),
                "value_irr": vol * last_p,
                "trades_count": 3200,
                "rsi_14": rsi,
                "ema_20": last_p * 0.97,
                "ema_50": last_p * 0.94,
                "sma_200": last_p * 0.88,
                "macd_hist": 120.0 if flow > 0 else -80.0,
                "support_level": last_p * 0.95,
                "resistance_level": last_p * 1.05,
                "pe_ratio": 7.2,
                "industry_avg_pe": 8.0,
                "eps_ttm": last_p / 7.2,
                "monthly_sales_growth_pct": 16.0,
                "net_margin_pct": 21.0,
                "codal_risk_flag": False,
                "buy_per_capita_irr": 420_000_000.0 if flow > 0 else 240_000_000.0,
                "sell_per_capita_irr": 290_000_000.0 if flow > 0 else 330_000_000.0,
                "buyer_power": 1.45 if flow > 0 else 0.72,
                "smart_money_flow_irr": flow,
                "queue_type": "NONE",
                "queue_value_irr": 0.0,
            }
        )
    return records


def fetch_raw_market_records() -> List[Dict[str, Any]]:
    proxy_rows = _fetch_from_proxy_service()
    if proxy_rows:
        print(f"Loaded {len(proxy_rows)} symbols from proxy JSON service.")
        return proxy_rows
    fallback = _fallback_symbols()
    print(f"Loaded {len(fallback)} symbols from fallback universe.")
    return fallback


def _build_one_symbol(row: Dict[str, Any]) -> SymbolInput:
    symbol = re.sub(
        r"\s+",
        " ",
        str(_pick_first(row, ["symbol", "ticker", "l18", "sym"], "")).strip(),
    )
    last_price = _to_float(
        _pick_first(row, ["last_price", "price", "close", "close_price", "pl", "pc", "last"], 0.0),
        0.0,
    )
    prev_close = _to_float(
        _pick_first(row, ["prev_close_price", "yesterday_price", "prev_close", "pdr", "py"], last_price),
        last_price,
    )
    close_price = _to_float(
        _pick_first(row, ["close_price", "close", "last_price", "pc"], last_price),
        last_price,
    )
    smart_flow = _to_float(
        _pick_first(row, ["smart_money_flow_irr", "net_money_flow", "real_buy_value", "money_flow"], 0.0),
        0.0,
    )
    support = _to_float(
        _pick_first(row, ["support_level", "support"], last_price * 0.95 if last_price > 0 else 0.0),
        0.0,
    )
    resistance = _to_float(
        _pick_first(row, ["resistance_level", "resistance"], last_price * 1.05 if last_price > 0 else 0.0),
        0.0,
    )

    return SymbolInput(
        symbol=symbol,
        name=str(_pick_first(row, ["name", "title", "company_name", "l30"], symbol)).strip(),
        industry=str(_pick_first(row, ["industry", "sector", "group_name", "cs"], "بورس و فرابورس")).strip(),
        market_segment=str(_pick_first(row, ["market_segment", "market"], "بورس")).strip(),
        status=str(_pick_first(row, ["status", "state"], "مجاز")).strip(),
        last_price=last_price,
        close_price=close_price,
        prev_close_price=prev_close,
        volume=int(_to_float(_pick_first(row, ["volume", "tot_tran_vol", "vol"], 0), 0.0)),
        avg_volume_30d=int(_to_float(_pick_first(row, ["avg_volume_30d", "avg_volume"], 0), 0.0)),
        value_irr=_to_float(_pick_first(row, ["value_irr", "trade_value", "value", "tot_tran_val"], 0.0), 0.0),
        trades_count=int(_to_float(_pick_first(row, ["trades_count", "trades", "tot_tran_num"], 0), 0.0)),
        rsi_14=_to_float(_pick_first(row, ["rsi_14", "rsi", "rsi14"], 50.0), 50.0),
        ema_20=_to_float(_pick_first(row, ["ema_20", "sma_20", "ma_20", "ma20"], last_price), last_price),
        ema_50=_to_float(_pick_first(row, ["ema_50", "sma_50", "ma_50", "ma50"], last_price), last_price),
        sma_200=_to_float(_pick_first(row, ["sma_200", "ma_200", "ma200"], last_price), last_price),
        macd_hist=_to_float(_pick_first(row, ["macd_hist", "macd"], 0.0), 0.0),
        support_level=support,
        resistance_level=resistance,
        pe_ratio=_to_float(_pick_first(row, ["pe_ratio", "pe", "p_e"], 0.0), 0.0),
        industry_avg_pe=_to_float(_pick_first(row, ["industry_avg_pe", "group_pe"], 0.0), 0.0),
        eps_ttm=_to_float(_pick_first(row, ["eps_ttm", "eps"], 0.0), 0.0),
        monthly_sales_growth_pct=_to_float(_pick_first(row, ["monthly_sales_growth_pct", "eps_growth", "growth"], 0.0), 0.0),
        net_margin_pct=_to_float(_pick_first(row, ["net_margin_pct", "net_margin"], 0.0), 0.0),
        codal_risk_flag=bool(_pick_first(row, ["codal_risk_flag"], False)),
        buy_per_capita_irr=_to_float(_pick_first(row, ["buy_per_capita_irr", "buy_per_capita"], 0.0), 0.0),
        sell_per_capita_irr=_to_float(_pick_first(row, ["sell_per_capita_irr", "sell_per_capita"], 0.0), 0.0),
        buyer_power=_to_float(_pick_first(row, ["buyer_power"], 1.0), 1.0),
        smart_money_flow_irr=smart_flow,
        queue_type=str(_pick_first(row, ["queue_type"], "NONE")).strip(),
        queue_value_irr=_to_float(_pick_first(row, ["queue_value_irr"], 0.0), 0.0),
    )
def _build_detailed_blocks(inp: SymbolInput, res: Dict[str, Any], smart_flow: float) -> Dict[str, Any]:
    price_change_pct = (
        ((inp.last_price - inp.prev_close_price) / inp.prev_close_price) * 100.0
        if inp.prev_close_price > 0
        else 0.0
    )

    if inp.rsi_14 >= 70:
        rsi_status = "اشباع خرید (ریسک اصلاح کوتاه‌مدت)"
    elif inp.rsi_14 <= 30:
        rsi_status = "اشباع فروش (محدوده برگشت احتمالی)"
    elif inp.rsi_14 >= 55:
        rsi_status = "متمایل به صعود"
    elif inp.rsi_14 <= 45:
        rsi_status = "متمایل به نزول"
    else:
        rsi_status = "خنثی و متعادل"

    if inp.last_price >= inp.ema_20 >= inp.ema_50:
        ma_trend = "روند کوتاه‌مدت و میان‌مدت صعودی (قیمت بالای EMA20 و EMA50)"
    elif inp.last_price <= inp.ema_20 <= inp.ema_50:
        ma_trend = "روند کوتاه‌مدت و میان‌مدت نزولی (قیمت زیر میانگین‌های متحرک)"
    else:
        ma_trend = "روند نوسانی یا در حال تغییر جهت"

    macd_status = "مثبت و حامی مومنتوم خرید" if inp.macd_hist > 0 else ("منفی و تحت فشار فروش" if inp.macd_hist < 0 else "خنثی")

    vol_ratio = (inp.volume / inp.avg_volume_30d) if inp.avg_volume_30d > 0 else 1.0
    if vol_ratio >= 1.5:
        vol_status = f"حجم معاملات پرقدرت ({vol_ratio:.1f} برابر میانگین ۳۰ روزه)"
    elif vol_ratio >= 0.8:
        vol_status = f"حجم معاملات نرمال ({vol_ratio:.1f} برابر میانگین ۳۰ روزه)"
    else:
        vol_status = f"حجم معاملات کم‌رمق ({vol_ratio:.1f} برابر میانگین ۳۰ روزه)"

    if inp.pe_ratio > 0 and inp.industry_avg_pe > 0:
        if inp.pe_ratio < inp.industry_avg_pe * 0.85:
            pe_status = f"ارزان‌تر از میانگین صنعت (P/E سهم {inp.pe_ratio:.1f} در برابر {inp.industry_avg_pe:.1f} گروه)"
        elif inp.pe_ratio > inp.industry_avg_pe * 1.2:
            pe_status = f"گران‌تر از میانگین صنعت (P/E سهم {inp.pe_ratio:.1f} در برابر {inp.industry_avg_pe:.1f} گروه)"
        else:
            pe_status = f"هم‌سطح میانگین صنعت (P/E سهم {inp.pe_ratio:.1f} در برابر {inp.industry_avg_pe:.1f} گروه)"
    else:
        pe_status = f"P/E ثبت‌شده: {inp.pe_ratio:.1f} (نیاز به پایش گزارش‌های مالی جدید)"
    raw_notes = res.get("notes") if isinstance(res.get("notes"), dict) else {}
    tech_notes = [str(x) for x in (raw_notes.get("technical") or []) if str(x).strip()]
    tablo_notes = [str(x) for x in (raw_notes.get("tablo") or []) if str(x).strip()]
    funda_notes = [str(x) for x in (raw_notes.get("fundamental") or []) if str(x).strip()]

    tech_description = " ".join(
        tech_notes
        + [
            f"وضعیت RSI(14) برابر {inp.rsi_14:.1f} ({rsi_status}) است.",
            f"{ma_trend} و اندیکاتور MACD در وضعیت {macd_status} قرار دارد.",
            f"حمایت کلیدی {inp.support_level:,.0f} ریال و مقاومت پیش‌رو {inp.resistance_level:,.0f} ریال برآورد می‌شود.",
        ]
    ).strip()

    tablo_description = " ".join(
        tablo_notes
        + [
            f"{vol_status}.",
            f"جریان پول هوشمند {'ورودی' if smart_flow > 0 else ('خروجی' if smart_flow < 0 else 'خنثی')} به مبلغ {abs(smart_flow):,.0f} ریال ثبت شده است.",
            f"سرانه خرید {inp.buy_per_capita_irr:,.0f} ریال در برابر سرانه فروش {inp.sell_per_capita_irr:,.0f} ریال و قدرت خریدار {inp.buyer_power:.2f} ارزیابی می‌شود.",
        ]
    ).strip()

    funda_description = " ".join(
        funda_notes
        + [
            f"{pe_status}.",
            f"EPS حدود {inp.eps_ttm:,.0f} ریال، رشد فروش ماهانه {inp.monthly_sales_growth_pct:.1f}% و حاشیه سود خالص {inp.net_margin_pct:.1f}% است.",
            f"وضعیت ریسک کدال: {'دارای هشدار ریسک' if inp.codal_risk_flag else 'بدون هشدار ریسک ویژه'}.",
        ]
    ).strip()

    return {
        "price_change_pct": round(price_change_pct, 2),
        "technical_analysis": {
            "rsi_14": round(inp.rsi_14, 2),
            "rsi_status": rsi_status,
            "ema_20": round(inp.ema_20, 2),
            "ema_50": round(inp.ema_50, 2),
            "sma_200": round(inp.sma_200, 2),
            "macd_hist": round(inp.macd_hist, 2),
            "macd_status": macd_status,
            "ma_trend": ma_trend,
            "support_level": round(inp.support_level, 2),
            "resistance_level": round(inp.resistance_level, 2),
            "stop_loss": round(_to_float(res.get("stop_loss"), 0.0), 2),
            "description": tech_description,
        },
        "tablo_analysis": {
            "volume": inp.volume,
            "avg_volume_30d": inp.avg_volume_30d,
            "volume_ratio": round(vol_ratio, 2),
            "volume_status": vol_status,
            "smart_money_flow_irr": round(smart_flow, 2),
            "smart_money_in": smart_flow > 0,
            "buy_per_capita_irr": round(inp.buy_per_capita_irr, 2),
            "sell_per_capita_irr": round(inp.sell_per_capita_irr, 2),
            "buyer_power": round(inp.buyer_power, 2),
            "queue_type": inp.queue_type,
            "description": tablo_description,
        },
        "fundamental_analysis": {
            "pe_ratio": round(inp.pe_ratio, 2),
            "industry_avg_pe": round(inp.industry_avg_pe, 2),
            "pe_status": pe_status,
            "eps_ttm": round(inp.eps_ttm, 2),
            "monthly_sales_growth_pct": round(inp.monthly_sales_growth_pct, 2),
            "net_margin_pct": round(inp.net_margin_pct, 2),
            "codal_risk_flag": inp.codal_risk_flag,
            "description": funda_description,
        },
    }
def main() -> None:
    records = fetch_raw_market_records()
    items: List[Dict[str, Any]] = []
    skipped_errors: List[Dict[str, Any]] = []

    for row in records:
        sym = re.sub(
            r"\s+",
            " ",
            str(_pick_first(row, ["symbol", "ticker", "l18", "sym"], "")).strip(),
        )
        if not sym:
            continue
        name = str(_pick_first(row, ["name", "title", "company_name", "l30"], sym)).strip()
        industry = str(_pick_first(row, ["industry", "sector", "group_name", "cs"], "بورس و فرابورس")).strip()
        try:
            inp = _build_one_symbol(row)
            res = evaluate_symbol(inp)
            scores = res.get("scores") if isinstance(res.get("scores"), dict) else {}
            smart_flow = _to_float(
                _pick_first(row, ["smart_money_flow_irr", "net_money_flow", "real_buy_value", "money_flow"], 0.0),
                0.0,
            )
            low_liq = bool(res.get("low_liquidity_warning", False))
            liq_label = str(res.get("liquidity_label") or "نقدشوندگی مناسب")
            if liq_label.startswith("(0.0)"):
                liq_label = "نقدشوندگی مناسب"

            blocks = _build_detailed_blocks(inp, res, smart_flow)
            full_summary = (
                f"تکنیکال: {blocks['technical_analysis']['description']} | "
                f"تابلو: {blocks['tablo_analysis']['description']} | "
                f"بنیادی: {blocks['fundamental_analysis']['description']}"
            )

            items.append(
                {
                    "symbol": sym,
                    "name": name,
                    "industry": industry,
                    "last_price": inp.last_price,
                    "price_change_pct": blocks["price_change_pct"],
                    "total_score": _to_float(res.get("total_score"), 0.0),
                    "tech_score": _to_float(scores.get("technical"), 0.0),
                    "tablo_score": _to_float(scores.get("tablo"), 0.0),
                    "funda_score": _to_float(scores.get("fundamental"), 0.0),
                    "rsi": inp.rsi_14,
                    "smart_money_in": smart_flow > 0,
                    "low_liquidity": low_liq,
                    "liquidity_text": liq_label,
                    "action_title": str(res.get("recommendation_title") or "بررسی ورود با مدیریت ریسک"),
                    "entry_zone": f"{inp.support_level:,.0f} تا {inp.last_price:,.0f} ریال",
                    "stop_loss_text": f"{_to_float(res.get('stop_loss'), 0.0):,.0f} ریال",
                    "summary": full_summary,
                    "technical_analysis": blocks["technical_analysis"],
                    "tablo_analysis": blocks["tablo_analysis"],
                    "fundamental_analysis": blocks["fundamental_analysis"],
                }
            )
        except Exception as exc:
            skipped_errors.append({"symbol": sym, "error": str(exc)})

    items.sort(key=lambda x: x["total_score"], reverse=True)

    top_picks = [
        item
        for item in items
        if not item["low_liquidity"] and not item["fundamental_analysis"]["codal_risk_flag"]
    ][:25]
    if not top_picks:
        top_picks = items[:25]

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total_processed": len(records),
        "returned_count": len(items),
        "skipped_count": len(skipped_errors),
        "skipped_errors": skipped_errors,
        "disclaimer": "این خروجی صرفاً ابزار کمکی تحلیل و مدیریت ریسک است و توصیه قطعی خرید یا فروش محسوب نمی‌شود.",
        "top_picks": top_picks,
        "items": items,
    }

    with open("market_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Exported {len(items)} symbols to market_data.json")


if __name__ == "__main__":
    main()
