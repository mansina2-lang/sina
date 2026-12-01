import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/market_models.dart';
import '../services/market_service.dart';
import 'stock_detail_screen.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final MarketService _service = MarketService();
  final TextEditingController _searchController = TextEditingController();
  final NumberFormat _numFmt = NumberFormat('#,##0', 'en_US');

  int _currentTab = 0;
  bool _loading = true;
  String? _error;
  MarketPayload? _payload;
  Set<String> _watchlist = {};

  String _searchQuery = '';
  String _selectedIndustry = 'همه صنایع';
  String _topPickFilter = 'همه';
  String _marketSort = 'امتیاز کل';
  bool _onlySmartMoneyIn = true;
  bool _onlyNoCodalRisk = false;
  bool _hideLowLiquidity = false;

  @override
  void initState() {
    super.initState();
    _loadAll();
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  Future<void> _loadAll() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final results = await Future.wait([
        _service.fetchMarketData(),
        _service.loadWatchlist(),
      ]);
      if (!mounted) return;
      setState(() {
        _payload = results[0] as MarketPayload;
        _watchlist = results[1] as Set<String>;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _onToggleWatch(String symbol) async {
    final updated = await _service.toggleWatchlist(symbol);
    if (!mounted) return;
    setState(() => _watchlist = updated);
  }

  Future<void> _openDetail(StockItem item) async {
    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => StockDetailScreen(
          item: item,
          isWatched: _watchlist.contains(item.symbol),
          onToggleWatch: () => _onToggleWatch(item.symbol),
        ),
      ),
    );
    final freshWatch = await _service.loadWatchlist();
    if (mounted) setState(() => _watchlist = freshWatch);
  }

  List<String> _industries(List<StockItem> items) {
    final set = <String>{'همه صنایع'};
    for (final s in items) {
      if (s.industry.trim().isNotEmpty) set.add(s.industry.trim());
    }
    return set.toList();
  }

  bool _matchesCommon(StockItem s) {
    final q = _searchQuery.trim().toLowerCase();
    final matchSearch = q.isEmpty ||
        s.symbol.toLowerCase().contains(q) ||
        s.name.toLowerCase().contains(q) ||
        s.industry.toLowerCase().contains(q);
    final matchInd = _selectedIndustry == 'همه صنایع' || s.industry == _selectedIndustry;
    final matchLiq = !_hideLowLiquidity || !s.lowLiquidity;
    return matchSearch && matchInd && matchLiq;
  }

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: ui.TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('داشبورد تحلیلی سینا', style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold)),
              if (_payload != null && _payload!.updatedAt.isNotEmpty)
                Text(
                  'آپدیت: ${_payload!.updatedAt.replaceAll('T', ' ').substring(0, _payload!.updatedAt.length >= 16 ? 16 : _payload!.updatedAt.length)} | ${_payload!.returnedCount} نماد',
                  style: const TextStyle(fontSize: 11),
                ),
            ],
          ),
          actions: [
            IconButton(
              onPressed: _loadAll,
              icon: const Icon(Icons.refresh),
              tooltip: 'به‌روزرسانی داده‌ها',
            ),
          ],
        ),
        body: _buildBody(),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _currentTab,
          onDestinationSelected: (idx) => setState(() => _currentTab = idx),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.stars_outlined), selectedIcon: Icon(Icons.stars), label: 'پیشنهادی‌ها'),
            NavigationDestination(icon: Icon(Icons.candlestick_chart_outlined), selectedIcon: Icon(Icons.candlestick_chart), label: 'بازار'),
            NavigationDestination(icon: Icon(Icons.water_drop_outlined), selectedIcon: Icon(Icons.water_drop), label: 'پول هوشمند'),
            NavigationDestination(icon: Icon(Icons.account_balance_outlined), selectedIcon: Icon(Icons.account_balance), label: 'بنیادی'),
            NavigationDestination(icon: Icon(Icons.bookmark_border), selectedIcon: Icon(Icons.bookmark), label: 'دیده‌بان'),
          ],
        ),
      ),
    );
  }
  Widget _buildBody() {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null || _payload == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(_error ?? 'خطای نامشخص', textAlign: TextAlign.center),
              const SizedBox(height: 12),
              ElevatedButton.icon(
                onPressed: _loadAll,
                icon: const Icon(Icons.refresh),
                label: const Text('تلاش مجدد'),
              ),
            ],
          ),
        ),
      );
    }

    final p = _payload!;
    return Column(
      children: [
        _buildSearchAndIndustryBar(p.items),
        Expanded(
          child: switch (_currentTab) {
            0 => _buildTopPicksTab(p.topPicks),
            1 => _buildMarketTab(p.items),
            2 => _buildSmartMoneyTab(p.items),
            3 => _buildFundamentalTab(p.items),
            _ => _buildWatchlistTab(p.items),
          },
        ),
        Container(
          width: double.infinity,
          color: Theme.of(context).colorScheme.surfaceContainerHighest.withOpacity(0.6),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          child: Text(
            p.disclaimer,
            style: const TextStyle(fontSize: 10.5),
            textAlign: TextAlign.center,
          ),
        ),
      ],
    );
  }

  Widget _buildSearchAndIndustryBar(List<StockItem> allItems) {
    final industries = _industries(allItems);
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 10, 12, 6),
      child: Row(
        children: [
          Expanded(
            flex: 3,
            child: TextField(
              controller: _searchController,
              onChanged: (v) => setState(() => _searchQuery = v),
              decoration: InputDecoration(
                hintText: 'جستجوی نماد یا نام شرکت...',
                prefixIcon: const Icon(Icons.search),
                suffixIcon: _searchQuery.isEmpty
                    ? null
                    : IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchController.clear();
                          setState(() => _searchQuery = '');
                        },
                      ),
                isDense: true,
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            flex: 2,
            child: DropdownButtonFormField<String>(
              value: industries.contains(_selectedIndustry) ? _selectedIndustry : 'همه صنایع',
              isExpanded: true,
              decoration: InputDecoration(
                isDense: true,
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
              ),
              items: industries
                  .map((ind) => DropdownMenuItem(value: ind, child: Text(ind, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12))))
                  .toList(),
              onChanged: (val) => setState(() => _selectedIndustry = val ?? 'همه صنایع'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTopPicksTab(List<StockItem> picks) {
    var list = picks.where(_matchesCommon).toList();
    if (_topPickFilter == 'تکنیکال') {
      list.sort((a, b) => b.techScore.compareTo(a.techScore));
    } else if (_topPickFilter == 'پول هوشمند') {
      list = list.where((s) => s.smartMoneyIn).toList()
        ..sort((a, b) => b.tablo.smartMoneyFlowIrr.compareTo(a.tablo.smartMoneyFlowIrr));
    } else if (_topPickFilter == 'بنیادی') {
      list.sort((a, b) => b.fundaScore.compareTo(a.fundaScore));
    }

    return Column(
      children: [
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          child: Row(
            children: ['همه', 'تکنیکال', 'پول هوشمند', 'بنیادی'].map((f) {
              final selected = _topPickFilter == f;
              return Padding(
                padding: const EdgeInsets.only(left: 6),
                child: ChoiceChip(
                  label: Text(f),
                  selected: selected,
                  onSelected: (_) => setState(() => _topPickFilter = f),
                ),
              );
            }).toList(),
          ),
        ),
        Expanded(child: _buildStockList(list, emptyText: 'نماد پیشنهادی مطابق فیلتر یافت نشد.')),
      ],
    );
  }

  Widget _buildMarketTab(List<StockItem> all) {
    final list = all.where(_matchesCommon).toList();
    if (_marketSort == 'بیشترین رشد') {
      list.sort((a, b) => b.priceChangePct.compareTo(a.priceChangePct));
    } else if (_marketSort == 'بالاترین RSI') {
      list.sort((a, b) => b.rsi.compareTo(a.rsi));
    } else if (_marketSort == 'کمترین RSI') {
      list.sort((a, b) => a.rsi.compareTo(b.rsi));
    } else {
      list.sort((a, b) => b.totalScore.compareTo(a.totalScore));
    }

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          child: Row(
            children: [
              FilterChip(
                label: const Text('حذف کم‌نقدشونده‌ها', style: TextStyle(fontSize: 12)),
                selected: _hideLowLiquidity,
                onSelected: (v) => setState(() => _hideLowLiquidity = v),
              ),
              const Spacer(),
              DropdownButton<String>(
                value: _marketSort,
                underline: const SizedBox(),
                items: ['امتیاز کل', 'بیشترین رشد', 'بالاترین RSI', 'کمترین RSI']
                    .map((s) => DropdownMenuItem(value: s, child: Text('مرتب‌سازی: $s', style: const TextStyle(fontSize: 12))))
                    .toList(),
                onChanged: (v) => setState(() => _marketSort = v ?? 'امتیاز کل'),
              ),
            ],
          ),
        ),
        Expanded(child: _buildStockList(list, emptyText: 'نمادی با این مشخصات پیدا نشد.')),
      ],
    );
  }
  Widget _buildSmartMoneyTab(List<StockItem> all) {
    final list = all
        .where((s) => _matchesCommon(s) && (!_onlySmartMoneyIn || s.smartMoneyIn))
        .toList()
      ..sort((a, b) => b.tablo.smartMoneyFlowIrr.compareTo(a.tablo.smartMoneyFlowIrr));

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          child: Row(
            children: [
              FilterChip(
                label: const Text('فقط ورود پول هوشمند', style: TextStyle(fontSize: 12)),
                selected: _onlySmartMoneyIn,
                onSelected: (v) => setState(() => _onlySmartMoneyIn = v),
              ),
              const SizedBox(width: 8),
              Text('${list.length} نماد', style: const TextStyle(fontSize: 12)),
            ],
          ),
        ),
        Expanded(child: _buildStockList(list, emptyText: 'نمادی با جریان پول هوشمند مطابق فیلتر نیست.')),
      ],
    );
  }

  Widget _buildFundamentalTab(List<StockItem> all) {
    final list = all
        .where((s) => _matchesCommon(s) && (!_onlyNoCodalRisk || !s.fundamental.codalRiskFlag))
        .toList()
      ..sort((a, b) => b.fundaScore.compareTo(a.fundaScore));

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          child: Row(
            children: [
              FilterChip(
                label: const Text('بدون هشدار ریسک کدال', style: TextStyle(fontSize: 12)),
                selected: _onlyNoCodalRisk,
                onSelected: (v) => setState(() => _onlyNoCodalRisk = v),
              ),
              const SizedBox(width: 8),
              Text('${list.length} نماد', style: const TextStyle(fontSize: 12)),
            ],
          ),
        ),
        Expanded(child: _buildStockList(list, emptyText: 'نماد بنیادی مطابق فیلتر یافت نشد.')),
      ],
    );
  }

  Widget _buildWatchlistTab(List<StockItem> all) {
    final list = all.where((s) => _watchlist.contains(s.symbol) && _matchesCommon(s)).toList();
    return _buildStockList(
      list,
      emptyText: 'دیده‌بان شما خالی است. روی آیکون نشانک کنار هر نماد بزنید تا اضافه شود.',
    );
  }

  Widget _buildStockList(List<StockItem> list, {required String emptyText}) {
    if (list.isEmpty) {
      return Center(child: Padding(padding: const EdgeInsets.all(24), child: Text(emptyText, textAlign: TextAlign.center)));
    }
    return ListView.builder(
      padding: const EdgeInsets.all(12),
      itemCount: list.length,
      itemBuilder: (context, index) => _buildStockCard(list[index]),
    );
  }

  Widget _buildStockCard(StockItem s) {
    final isPositive = s.priceChangePct >= 0;
    final changeColor = isPositive ? Colors.green.shade700 : Colors.red.shade700;
    final isWatched = _watchlist.contains(s.symbol);

    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      elevation: 1.5,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      child: InkWell(
        borderRadius: BorderRadius.circular(14),
        onTap: () => _openDetail(s),
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Text(s.symbol, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                            const SizedBox(width: 8),
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                              decoration: BoxDecoration(
                                color: Colors.blueGrey.withOpacity(0.12),
                                borderRadius: BorderRadius.circular(8),
                              ),
                              child: Text('امتیاز ${s.totalScore.toStringAsFixed(1)}', style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600)),
                            ),
                          ],
                        ),
                        Text('${s.name} • ${s.industry}', style: const TextStyle(fontSize: 12), maxLines: 1, overflow: TextOverflow.ellipsis),
                      ],
                    ),
                  ),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      Text('${_numFmt.format(s.lastPrice)} ریال', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
                      Text(
                        '${isPositive ? '+' : ''}${s.priceChangePct.toStringAsFixed(2)}%',
                        style: TextStyle(color: changeColor, fontWeight: FontWeight.bold, fontSize: 12),
                      ),
                    ],
                  ),
                  IconButton(
                    onPressed: () => _onToggleWatch(s.symbol),
                    icon: Icon(isWatched ? Icons.bookmark : Icons.bookmark_border),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [
                  _badge(s.actionTitle, Colors.indigo),
                  _badge(s.smartMoneyIn ? 'ورود پول هوشمند' : 'خروج/خنثی پول', s.smartMoneyIn ? Colors.teal : Colors.orange),
                  _badge('RSI: ${s.rsi.toStringAsFixed(1)}', Colors.purple),
                  if (s.lowLiquidity) _badge(s.liquidityText, Colors.amber.shade900),
                  if (s.fundamental.codalRiskFlag) _badge('ریسک کدال', Colors.red),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                'محدوده ورود: ${s.entryZone}  |  حد ضرر: ${s.stopLossText}',
                style: const TextStyle(fontSize: 11.5, fontWeight: FontWeight.w500),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _badge(String text, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: color.withOpacity(0.12),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Text(text, style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w600)),
    );
  }
}
