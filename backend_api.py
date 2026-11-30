from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


@dataclass
class SymbolInput:
    symbol: str
    name: str
    industry: str
    market_segment: str
    status: str
    last_price: float
    close_price: float
    prev_close_price: float
    volume: int
    avg_volume_30d: int
    value_irr: float
    trades_count: int
    rsi_14: float
    ema_20: float
    ema_50: float
    sma_200: float
    macd_hist: float
    support_level: float
    resistance_level: float
    pe_ratio: float
    industry_avg_pe: float
    eps_ttm: float
    monthly_sales_growth_pct: float
    net_margin_pct: float
    codal_risk_flag: bool = False
    buy_per_capita_irr: float = 0.0
    sell_per_capita_irr: float = 0.0
    buyer_power: float = 1.0
    smart_money_flow_irr: float = 0.0
    queue_type: str = "NONE"
    queue_value_irr: float = 0.0


def clamp(val: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, val))


def compute_technical_score(s: SymbolInput) -> tuple[float, List[str]]:
    score = 50.0
    notes: List[str] = []

    if s.last_price >= s.ema_20 and s.ema_20 >= s.ema_50:
        score += 16.0
        notes.append("قیمت بالای EMA20 و EMA50 قرار دارد.")
    elif s.last_price >= s.ema_20:
        score += 8.0
        notes.append("قیمت بالای EMA20 تثبیت شده است.")
    elif s.last_price < s.ema_50:
        score -= 14.0
        notes.append("قیمت زیر EMA50 است.")
    else:
        score -= 6.0
        notes.append("قیمت پایین‌تر از EMA20 است.")

    if s.rsi_14 < 30:
        score += 10.0
        notes.append(f"RSI روی {s.rsi_14:.1f} (اشباع فروش) است.")
    elif s.rsi_14 <= 65:
        score += 6.0
        notes.append(f"RSI متعادل ({s.rsi_14:.1f}) است.")
    elif s.rsi_14 <= 75:
        score -= 5.0
        notes.append(f"RSI نزدیک اشباع خرید ({s.rsi_14:.1f}) است.")
    else:
        score -= 14.0
        notes.append(f"RSI در اشباع خرید شدید ({s.rsi_14:.1f}) است.")

    vol_ratio = (s.volume / s.avg_volume_30d) if s.avg_volume_30d > 0 else 1.0
    if s.macd_hist > 0 and vol_ratio >= 1.1:
        score += 12.0
        notes.append(f"MACD مثبت و حجم {vol_ratio:.1f} برابر میانگین ۳۰ روزه است.")
    elif s.macd_hist > 0:
        score += 5.0
        notes.append("MACD رو به مثبت شدن است.")
    elif s.macd_hist < 0 and vol_ratio >= 1.2:
        score -= 10.0
        notes.append("فشار فروش با حجم بالاتر از میانگین دیده می‌شود.")

    if s.resistance_level > 0:
        dist_pct = ((s.resistance_level - s.last_price) / s.resistance_level) * 100
        if 0 <= dist_pct <= 2.5:
            score -= 4.0
            notes.append(f"نزدیک مقاومت {s.resistance_level:,.0f} ریال است.")
        elif dist_pct < 0:
            score += 6.0
            notes.append(f"مقاومت {s.resistance_level:,.0f} ریال شکسته شده است.")

    return round(clamp(score), 1), notes


def compute_fundamental_score(s: SymbolInput) -> tuple[float, List[str]]:
    score = 50.0
    notes: List[str] = []

    if s.pe_ratio > 0 and s.industry_avg_pe > 0:
        rel = s.pe_ratio / s.industry_avg_pe
        if rel <= 0.75:
            score += 18.0
            notes.append(f"P/E ({s.pe_ratio:.1f}) کمتر از میانگین گروه ({s.industry_avg_pe:.1f}) است.")
        elif rel <= 1.05:
            score += 8.0
            notes.append(f"P/E ({s.pe_ratio:.1f}) هم‌سطح میانگین گروه ({s.industry_avg_pe:.1f}) است.")
        elif rel <= 1.4:
            score -= 7.0
            notes.append(f"P/E ({s.pe_ratio:.1f}) بالاتر از میانگین گروه ({s.industry_avg_pe:.1f}) است.")
        else:
            score -= 16.0
            notes.append(f"P/E ({s.pe_ratio:.1f}) به شکل محسوسی بالاتر از میانگین گروه است.")
    else:
        score -= 8.0
        notes.append("P/E نامشخص یا منفی است.")

    if s.monthly_sales_growth_pct >= 25:
        score += 12.0
        notes.append(f"رشد فروش ماهانه {s.monthly_sales_growth_pct:+.1f}% است.")
    elif s.monthly_sales_growth_pct >= 5:
        score += 6.0
        notes.append(f"رشد فروش ماهانه مثبت ({s.monthly_sales_growth_pct:+.1f}%) است.")
    elif s.monthly_sales_growth_pct < -10:
        score -= 10.0
        notes.append(f"کاهش فروش ماهانه ({s.monthly_sales_growth_pct:+.1f}%) ثبت شده است.")

    if s.net_margin_pct >= 18:
        score += 8.0
        notes.append(f"حاشیه سود خالص {s.net_margin_pct:.1f}% است.")
    elif s.net_margin_pct < 0:
        score -= 12.0
        notes.append("شرکت در زیان خالص است.")

    if s.codal_risk_flag:
        score -= 12.0
        notes.append("هشدار اطلاعیه کدال برای این نماد فعال است.")

    return round(clamp(score), 1), notes


def compute_tablo_score(s: SymbolInput) -> tuple[float, List[str]]:
    score = 50.0
    notes: List[str] = []

    if s.sell_per_capita_irr > 0:
        ratio = s.buy_per_capita_irr / s.sell_per_capita_irr
        if ratio >= 1.5:
            score += 18.0
            notes.append("سرانه خرید حقیقی قوی‌تر از سرانه فروش است.")
        elif ratio >= 1.05:
            score += 8.0
            notes.append("سرانه خرید حقیقی کمی بالاتر از فروش است.")
        elif ratio < 0.7:
            score -= 16.0
            notes.append("سرانه فروش حقیقی بزرگ‌تر از سرانه خرید است.")
        else:
            score -= 5.0
            notes.append("سرانه خرید و فروش تقریباً متعادل است.")

    if s.smart_money_flow_irr > 0:
        score += 14.0
        notes.append("ورود پول هوشمند مثبت است.")
    elif s.smart_money_flow_irr < 0:
        score -= 15.0
        notes.append("خروج پول هوشمند دیده می‌شود.")

    if s.buyer_power >= 1.4:
        score += 7.0
        notes.append(f"قدرت خریدار ({s.buyer_power:.2f}) مناسب است.")
    elif s.buyer_power < 0.8:
        score -= 7.0
        notes.append(f"قدرت خریدار ({s.buyer_power:.2f}) ضعیف است.")

    if s.queue_type == "BUY_QUEUE" and s.queue_value_irr > 0:
        score += 6.0
        notes.append("
tems": rows}


@app.get("/api/v1/symbols/{symbol}")
def get_symbol(symbol: str) -> Dict[str, Any]:
    for x in SAMPLE_UNIVERSE:
        if x.symbol == symbol:
            return evaluate_symbol(x)
    raise HTTPException(status_code=404, detail="نماد یافت نشد")
def evaluate_market_batch(
    universe: List[SymbolInput],
    weights: Optional[Dict[str, float]] = None,
    exclude_low_liquidity: bool = False,
    min_score: float = 0.0,
) -> Dict[str, Any]:
    evaluated: List[Dict[str, Any]] = []
    skipped_errors: List[Dict[str, str]] = []

    for item in universe:
        try:
            res = evaluate_symbol(item, weights=weights)
            if exclude_low_liquidity and res["low_liquidity_warning"]:
                continue
            if res["total_score"] < min_score:
                continue
            evaluated.append(res)
        except Exception as exc:
            skipped_errors.append({
                "symbol": getattr(item, "symbol", "UNKNOWN"),
                "error": str(exc),
            })

    evaluated.sort(key=lambda x: x["total_score"], reverse=True)

    return {
        "total_processed": len(universe),
        "returned_count": len(evaluated),
        "skipped_count": len(skipped_errors),
        "skipped_errors": skipped_errors,
        "disclaimer": "این خروجی صرفاً ابزار کمکی تحلیل و مدیریت ریسک است و توصیه قطعی خرید یا فروش محسوب نمی‌شود.",
        "items": evaluated,
    }
import json


def export_market_batch_json(
    universe: List[SymbolInput],
    output_path: str = "market_data.json",
    weights: Optional[Dict[str, float]] = None,
    exclude_low_liquidity: bool = False,
    min_score: float = 0.0,
) -> Dict[str, Any]:
    batch = evaluate_market_batch(
        universe=universe,
        weights=weights,
        exclude_low_liquidity=exclude_low_liquidity,
        min_score=min_score,
    )
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)
    return batch

