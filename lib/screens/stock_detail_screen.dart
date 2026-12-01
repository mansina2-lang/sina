import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/market_models.dart';

class StockDetailScreen extends StatelessWidget {
  final StockItem item;
  final bool isWatched;
  final VoidCallback onToggleWatch;

  StockDetailScreen({
    super.key,
    required this.item,
    required this.isWatched,
    required this.onToggleWatch,
  });

  final NumberFormat _numFmt = NumberFormat('#,##0.##', 'en_US');

  @override
  Widget build(BuildContext context) {
    final isPositive = item.priceChangePct >= 0;

    return Directionality(
      textDirection: ui.TextDirection.rtl,
      child: DefaultTabController(
        length: 3,
        child: Scaffold(
          appBar: AppBar(
            title: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('${item.symbol} (${item.name})', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                Text('${item.industry} • آخرین قیمت: ${_numFmt.format(item.lastPrice)} ریال', style: const TextStyle(fontSize: 11)),
              ],
            ),
            actions: [
              IconButton(
                onPressed: onToggleWatch,
                icon: Icon(isWatched ? Icons.bookmark : Icons.bookmark_border),
                tooltip: 'دیده‌بان',
              ),
            ],
            bottom: const TabBar(
              tabs: [
                Tab(text: 'تکنیکال'),
                Tab(text: 'تابلوخوانی'),
                Tab(text: 'بنیادی'),
              ],
            ),
          ),
          body: Column(
            children: [
              _buildTopSummaryBanner(context, isPositive),
              Expanded(
                child: TabBarView(
                  children: [
                    _buildTechnicalTab(item.technical),
                    _buildTabloTab(item.tablo),
                    _buildFundamentalTab(item.fundamental),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildTopSummaryBanner(BuildContext context, bool isPositive) {
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.all(12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest.withOpacity(0.65),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(item.actionTitle, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
              const Spacer(),
              Text(
                '${isPositive ? '+' : ''}${item.priceChangePct.toStringAsFixed(2)}%',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: isPositive ? Colors.green.shade700 : Colors.red.shade700,
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'امتیاز کل: ${item.totalScore.toStringAsFixed(1)}  |  تکنیکال: ${item.techScore.toStringAsFixed(1)}  |  تابلو: ${item.tabloScore.toStringAsFixed(1)}  |  بنیادی: ${item.fundaScore.toStringAsFixed(1)}',
            style: const TextStyle(fontSize: 11.5),
          ),
          const SizedBox(height: 4),
          Text(
            'محدوده ورود: ${item.entryZone}  •  حد ضرر: ${item.stopLossText}',
            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }

  Widget _buildTechnicalTab(TechnicalAnalysis t) {
    return ListView(
      padding: const EdgeInsets.all(12),
      children: [
        _descriptionCard('تحلیل جامع تکنیکال', t.description),
        _metricRow('شاخص RSI(14)', '${t.rsi14.toStringAsFixed(2)} (${t.rsiStatus})'),
        _metricRow('روند میانگین‌ها', t.maTrend),
        _metricRow('EMA 20 / EMA 50 / SMA 200', '${_numFmt.format(t.ema20)} / ${_numFmt.format(t.ema50)} / ${_numFmt.format(t.sma200)}'),
        _metricRow('وضعیت MACD', '${t.macdStatus} (${t.macdHist.toStringAsFixed(2)})'),
        _metricRow('حمایت کلیدی', '${_numFmt.format(t.supportLevel)} ریال'),
        _metricRow('مقاومت پیش‌رو', '${_numFmt.format(t.resistanceLevel)} ریال'),
        _metricRow('حد ضرر پیشنهادی', '${_numFmt.format(t.stopLoss)} ریال'),
      ],
    );
  }

  Widget _buildTabloTab(TabloAnalysis tb) {
    return ListView(
      padding: const EdgeInsets.all(12),
      children: [
        _descriptionCard('تحلیل جامع تابلوخوانی و جریان پول', tb.description),
        _metricRow('وضعیت حجم', tb.volumeStatus),
        _metricRow('حجم معاملات / میانگین ۳۰ روزه', '${_numFmt.format(tb.volume)} / ${_numFmt.format(tb.avgVolume30d)}'),
        _metricRow('جریان پول هوشمند', '${tb.smartMoneyIn ? 'ورود' : 'خروج/خنثی'} (${_numFmt.format(tb.smartMoneyFlowIrr.abs())} ریال)'),
        _metricRow('سرانه خرید / سرانه فروش', '${_numFmt.format(tb.buyPerCapitaIrr)} / ${_numFmt.format(tb.sellPerCapitaIrr)} ریال'),
        _metricRow('قدرت خریدار', tb.buyerPower.toStringAsFixed(2)),
        _metricRow('وضعیت صف', tb.queueType),
      ],
    );
  }

  Widget _buildFundamentalTab(FundamentalAnalysis f) {
    return ListView(
      padding: const EdgeInsets.all(12),
      children: [
        _descriptionCard('تحلیل جامع بنیادی و صورت‌های مالی', f.description),
        _metricRow('وضعیت P/E', f.peStatus),
        _metricRow('P/E سهم / میانگین صنعت', '${f.peRatio.toStringAsFixed(2)} / ${f.industryAvgPe.toStringAsFixed(2)}'),
        _metricRow('EPS (سود هر سهم)', '${_numFmt.format(f.epsTtm)} ریال'),
        _metricRow('رشد فروش ماهانه', '${f.monthlySalesGrowthPct.toStringAsFixed(1)}%'),
        _metricRow('حاشیه سود خالص', '${f.netMarginPct.toStringAsFixed(1)}%'),
        _metricRow('وضعیت ریسک کدال', f.codalRiskFlag ? 'دارای هشدار ریسک' : 'بدون هشدار ریسک ویژه'),
      ],
    );
  }

  Widget _descriptionCard(String title, String text) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
            const SizedBox(height: 6),
            Text(text, style: const TextStyle(fontSize: 13, height: 1.6)),
          ],
        ),
      ),
    );
  }

  Widget _metricRow(String label, String value) {
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        border: Border.all(color: Colors.grey.withOpacity(0.25)),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(flex: 2, child: Text(label, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 12.5))),
          const SizedBox(width: 8),
          Expanded(flex: 3, child: Text(value, textAlign: TextAlign.left, style: const TextStyle(fontSize: 12.5))),
        ],
      ),
    );
  }
}
