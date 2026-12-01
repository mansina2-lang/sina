class TechnicalAnalysis {
  final double rsi14;
  final String rsiStatus;
  final double ema20;
  final double ema50;
  final double sma200;
  final double macdHist;
  final String macdStatus;
  final String maTrend;
  final double supportLevel;
  final double resistanceLevel;
  final double stopLoss;
  final String description;

  TechnicalAnalysis({
    required this.rsi14,
    required this.rsiStatus,
    required this.ema20,
    required this.ema50,
    required this.sma200,
    required this.macdHist,
    required this.macdStatus,
    required this.maTrend,
    required this.supportLevel,
    required this.resistanceLevel,
    required this.stopLoss,
    required this.description,
  });

  static double _d(dynamic v, [double fallback = 0.0]) {
    if (v == null) return fallback;
    if (v is num) return v.toDouble();
    return double.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  factory TechnicalAnalysis.fromJson(Map<String, dynamic>? json) {
    final j = json ?? const {};
    return TechnicalAnalysis(
      rsi14: _d(j['rsi_14'], 50.0),
      rsiStatus: (j['rsi_status'] ?? 'نامشخص').toString(),
      ema20: _d(j['ema_20']),
      ema50: _d(j['ema_50']),
      sma200: _d(j['sma_200']),
      macdHist: _d(j['macd_hist']),
      macdStatus: (j['macd_status'] ?? 'خنثی').toString(),
      maTrend: (j['ma_trend'] ?? 'نامشخص').toString(),
      supportLevel: _d(j['support_level']),
      resistanceLevel: _d(j['resistance_level']),
      stopLoss: _d(j['stop_loss']),
      description: (j['description'] ?? '').toString(),
    );
  }
}

class TabloAnalysis {
  final int volume;
  final int avgVolume30d;
  final double volumeRatio;
  final String volumeStatus;
  final double smartMoneyFlowIrr;
  final bool smartMoneyIn;
  final double buyPerCapitaIrr;
  final double sellPerCapitaIrr;
  final double buyerPower;
  final String queueType;
  final String description;

  TabloAnalysis({
    required this.volume,
    required this.avgVolume30d,
    required this.volumeRatio,
    required this.volumeStatus,
    required this.smartMoneyFlowIrr,
    required this.smartMoneyIn,
    required this.buyPerCapitaIrr,
    required this.sellPerCapitaIrr,
    required this.buyerPower,
    required this.queueType,
    required this.description,
  });

  static double _d(dynamic v, [double fallback = 0.0]) {
    if (v == null) return fallback;
    if (v is num) return v.toDouble();
    return double.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  static int _i(dynamic v, [int fallback = 0]) {
    if (v == null) return fallback;
    if (v is int) return v;
    if (v is num) return v.toInt();
    return int.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  factory TabloAnalysis.fromJson(Map<String, dynamic>? json) {
    final j = json ?? const {};
    return TabloAnalysis(
      volume: _i(j['volume']),
      avgVolume30d: _i(j['avg_volume_30d']),
      volumeRatio: _d(j['volume_ratio'], 1.0),
      volumeStatus: (j['volume_status'] ?? '').toString(),
      smartMoneyFlowIrr: _d(j['smart_money_flow_irr']),
      smartMoneyIn: j['smart_money_in'] == true,
      buyPerCapitaIrr: _d(j['buy_per_capita_irr']),
      sellPerCapitaIrr: _d(j['sell_per_capita_irr']),
      buyerPower: _d(j['buyer_power'], 1.0),
      queueType: (j['queue_type'] ?? 'NONE').toString(),
      description: (j['description'] ?? '').toString(),
    );
  }
}

class FundamentalAnalysis {
  final double peRatio;
  final double industryAvgPe;
  final String peStatus;
  final double epsTtm;
  final double monthlySalesGrowthPct;
  final double netMarginPct;
  final bool codalRiskFlag;
  final String description;

  FundamentalAnalysis({
    required this.peRatio,
    required this.industryAvgPe,
    required this.peStatus,
    required this.epsTtm,
    required this.monthlySalesGrowthPct,
    required this.netMarginPct,
    required this.codalRiskFlag,
    required this.description,
  });

  static double _d(dynamic v, [double fallback = 0.0]) {
    if (v == null) return fallback;
    if (v is num) return v.toDouble();
    return double.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  factory FundamentalAnalysis.fromJson(Map<String, dynamic>? json) {
    final j = json ?? const {};
    return FundamentalAnalysis(
      peRatio: _d(j['pe_ratio']),
      industryAvgPe: _d(j['industry_avg_pe']),
      peStatus: (j['pe_status'] ?? '').toString(),
      epsTtm: _d(j['eps_ttm']),
      monthlySalesGrowthPct: _d(j['monthly_sales_growth_pct']),
      netMarginPct: _d(j['net_margin_pct']),
      codalRiskFlag: j['codal_risk_flag'] == true,
      description: (j['description'] ?? '').toString(),
    );
  }
}
class StockItem {
  final String symbol;
  final String name;
  final String industry;
  final double lastPrice;
  final double priceChangePct;
  final double totalScore;
  final double techScore;
  final double tabloScore;
  final double fundaScore;
  final double rsi;
  final bool smartMoneyIn;
  final bool lowLiquidity;
  final String liquidityText;
  final String actionTitle;
  final String entryZone;
  final String stopLossText;
  final String summary;
  final TechnicalAnalysis technical;
  final TabloAnalysis tablo;
  final FundamentalAnalysis fundamental;

  StockItem({
    required this.symbol,
    required this.name,
    required this.industry,
    required this.lastPrice,
    required this.priceChangePct,
    required this.totalScore,
    required this.techScore,
    required this.tabloScore,
    required this.fundaScore,
    required this.rsi,
    required this.smartMoneyIn,
    required this.lowLiquidity,
    required this.liquidityText,
    required this.actionTitle,
    required this.entryZone,
    required this.stopLossText,
    required this.summary,
    required this.technical,
    required this.tablo,
    required this.fundamental,
  });

  static double _d(dynamic v, [double fallback = 0.0]) {
    if (v == null) return fallback;
    if (v is num) return v.toDouble();
    return double.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  factory StockItem.fromJson(Map<String, dynamic> json) {
    return StockItem(
      symbol: (json['symbol'] ?? '').toString().trim(),
      name: (json['name'] ?? json['symbol'] ?? '').toString().trim(),
      industry: (json['industry'] ?? 'بورس و فرابورس').toString().trim(),
      lastPrice: _d(json['last_price']),
      priceChangePct: _d(json['price_change_pct']),
      totalScore: _d(json['total_score']),
      techScore: _d(json['tech_score']),
      tabloScore: _d(json['tablo_score']),
      fundaScore: _d(json['funda_score']),
      rsi: _d(json['rsi'], 50.0),
      smartMoneyIn: json['smart_money_in'] == true,
      lowLiquidity: json['low_liquidity'] == true,
      liquidityText: (json['liquidity_text'] ?? 'نقدشوندگی مناسب').toString(),
      actionTitle: (json['action_title'] ?? 'بررسی ورود با مدیریت ریسک').toString(),
      entryZone: (json['entry_zone'] ?? '').toString(),
      stopLossText: (json['stop_loss_text'] ?? '').toString(),
      summary: (json['summary'] ?? '').toString(),
      technical: TechnicalAnalysis.fromJson(json['technical_analysis'] as Map<String, dynamic>?),
      tablo: TabloAnalysis.fromJson(json['tablo_analysis'] as Map<String, dynamic>?),
      fundamental: FundamentalAnalysis.fromJson(json['fundamental_analysis'] as Map<String, dynamic>?),
    );
  }
}

class MarketPayload {
  final String updatedAt;
  final int returnedCount;
  final String disclaimer;
  final List<StockItem> topPicks;
  final List<StockItem> items;

  MarketPayload({
    required this.updatedAt,
    required this.returnedCount,
    required this.disclaimer,
    required this.topPicks,
    required this.items,
  });

  factory MarketPayload.fromJson(Map<String, dynamic> json) {
    final rawTop = (json['top_picks'] as List?) ?? const [];
    final rawItems = (json['items'] as List?) ?? const [];

    List<StockItem> parseStocks(List<dynamic> source) {
      return source
          .where((e) => e is Map)
          .map((e) => StockItem.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList();
    }

    return MarketPayload(
      updatedAt: (json['updated_at'] ?? '').toString(),
      returnedCount: (json['returned_count'] as num?)?.toInt() ?? rawItems.length,
      disclaimer: (json['disclaimer'] ??
              'این خروجی صرفاً ابزار کمکی تحلیل و مدیریت ریسک است و توصیه قطعی خرید یا فروش محسوب نمی‌شود.')
          .toString(),
      topPicks: parseStocks(rawTop),
      items: parseStocks(rawItems),
    );
  }
}
