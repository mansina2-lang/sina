import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

const String kMarketJsonUrl =
    'https://raw.githubusercontent.com/mansina2-lang/sina/main/market_data.json';

void main() {
  runApp(const IranBourseApp());
}

class IranBourseApp extends StatelessWidget {
  const IranBourseApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'تحلیلگر جامع بورس ایران',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: const Color(0xFF0F766E),
        brightness: Brightness.light,
      ),
      home: const Directionality(
        textDirection: TextDirection.rtl,
        child: BourseDashboardPage(),
      ),
    );
  }
}

class SymbolCardData {
  final String symbol;
  final String name;
  final String industry;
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

  const SymbolCardData({
    required this.symbol,
    required this.name,
    required this.industry,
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
  });

  static double _toDouble(dynamic v, [double fallback = 0.0]) {
    if (v == null) return fallback;
    if (v is num) return v.toDouble();
    return double.tryParse(v.toString().replaceAll(',', '').trim()) ?? fallback;
  }

  factory SymbolCardData.fromJson(Map<String, dynamic> json) {
    final symbol = (json['symbol'] ?? json['ticker'] ?? '').toString().trim();
    final name = (json['name'] ?? symbol).toString().trim();
    final industry = (json['industry'] ?? 'سایر صنایع').toString().trim();
    final totalScore = _toDouble(json['total_score'] ?? json['score'], 0.0);
    final techScore =
        _toDouble(json['tech_score'] ?? json['technical_score'], 0.0);
    final tabloScore =
        _toDouble(json['tablo_score'] ?? json['orderbook_score'], 0.0);
    final fundaScore =
        _toDouble(json['funda_score'] ?? json['fundamental_score'], 0.0);
    final rsi = _toDouble(json['rsi'] ?? json['rsi_14'], 50.0);
    final lowLiquidity = json['low_liquidity'] == true;
    final smartMoneyIn = json['smart_money_in'] == true ||
        (json['net_money_flow'] is num && (json['net_money_flow'] as num) > 0);

    return SymbolCardData(
      symbol: symbol,
      name: name,
      industry: industry,
      totalScore: totalScore,
      techScore: techScore,
      tabloScore: tabloScore,
      fundaScore: fundaScore,
      rsi: rsi,
      smartMoneyIn: smartMoneyIn,
      lowLiquidity: lowLiquidity,
      liquidityText: (json['liquidity_text'] ??
              (lowLiquidity ? 'نقدشوندگی پایین' : 'نقدشوندگی مناسب'))
          .toString(),
      actionTitle: (json['action_title'] ??
              json['action'] ??
              'بررسی ورود با مدیریت ریسک')
          .toString(),
      entryZone: (json['entry_zone'] ?? 'محدوده حمایتی نزدیک').toString(),
      stopLossText: (json['stop_loss_text'] ??
              json['stop_loss'] ??
              'زیر حمایت معتبر')
          .toString(),
      summary: (json['summary'] ??
              json['reason'] ??
              'تحلیل ترکیبی تکنیکال، تابلوخوانی و فاندامنتال انجام شده است.')
          .toString(),
    );
  }
}

const List<SymbolCardData> kFallbackItems = [
  SymbolCardData(
    symbol: 'فولاد',
    name: 'مبارکه اصفهان',
    industry: 'فلزات اساسی',
    totalScore: 81.4,
    techScore: 84.0,
    tabloScore: 85.0,
    fundaScore: 74.0,
    rsi: 57.4,
    smartMoneyIn: true,
    lowLiquidity: false,
    liquidityText: 'نقدشوندگی بالا',
    actionTitle: 'ورود پله‌ای با حد ضرر',
    entryZone: '24,477 تا 25,098 ریال',
    stopLossText: '22,852 ریال',
    summary:
        'همسویی مناسب تکنیکال، تابلوخوانی و بنیاد دیده می‌شود. ورود پله‌ای را با رعایت حد ضرر بررسی کنید.',
  ),
  SymbolCardData(
    symbol: 'فملی',
    name: 'ملی صنایع مس ایران',
    industry: 'فلزات اساسی',
    totalScore: 79.8,
    techScore: 82.0,
    tabloScore: 80.0,
    fundaScore: 77.0,
    rsi: 61.0,
    smartMoneyIn: true,
    lowLiquidity: false,
    liquidityText: 'نقدشوندگی بالا',
    actionTitle: 'ورود پله‌ای با حد ضرر',
    entryZone: '30,929 تا 31,714 ریال',
    stopLossText: '29,516 ریال',
    summary:
        'روند و ورود پول در وضعیت مطلوب قرار دارند؛ حد ضرر را زیر حمایت کلیدی حفظ کنید.',
  ),
  SymbolCardData(
    symbol: 'خودرو',
    name: 'ایران خودرو',
    industry: 'خودرو و ساخت قطعات',
    totalScore: 66.2,
    techScore: 74.0,
    tabloScore: 72.0,
    fundaScore: 50.0,
    rsi: 62.1,
    smartMoneyIn: true,
    lowLiquidity: false,
    liquidityText: 'نقدشوندگی بالا',
    actionTitle: 'نوسان‌گیری کوتاه‌مدت محتاطانه',
    entryZone: '3,566 تا 3,656 ریال',
    stopLossText: '3,402 ریال',
    summary:
        'مومنتوم کوتاه‌مدت فعال است ولی امتیاز بنیادی متوسط است؛ مناسب نوسان‌گیری با حد ضرر نزدیک.',
  ),
  SymbolCardData(
    symbol: 'شستا',
    name: 'سرمایه‌گذاری تامین اجتماعی',
    industry: 'چندرشته‌ای صنعتی',
    totalScore: 52.5,
    techScore: 34.0,
    tabloScore: 33.0,
    fundaScore: 94.0,
    rsi: 38.2,
    smartMoneyIn: false,
    lowLiquidity: false,
    liquidityText: 'نقدشوندگی بالا',
    actionTitle: 'صبر تا تایید روند و ورود پول',
    entryZone: '13,908 تا 14,261 ریال',
    stopLossText: '13,445 ریال',
    summary:
        'بنیاد ارزنده است اما تکنیکال و تابلو هنوز تایید صعود نداده‌اند؛ منتظر تغییر جریان پول بمانید.',
  ),
];

class BourseDashboardPage extends StatefulWidget {
  const BourseDashboardPage({super.key});

  @override
  State<BourseDashboardPage> createState() => _BourseDashboardPageState();
}

class _BourseDashboardPageState extends State<BourseDashboardPage> {
  List<SymbolCardData> _items = List<SymbolCardData>.from(kFallbackItems);
  bool _isLoading = false;
  String _statusNote = 'داده داخلی آماده است';
  String _search = '';
  bool _onlySmartMoney = false;
  bool _hideLowLiquidity = true;

  @override
  void initState() {
    super.initState();
    _loadMarketData();
  }

  Future<void> _loadMarketData() async {
    if (kMarketJsonUrl.contains('GITHUB_USER/REPO_NAME')) {
      setState(() {
        _statusNote = 'آدرس مخزن تنظیم نشده؛ نمایش داده داخلی';
      });
      return;
    }

    setState(() {
      _isLoading = true;
    });

    try {
      final uri = Uri.parse(
        '$kMarketJsonUrl?t=${DateTime.now().millisecondsSinceEpoch}',
      );
      final response = await http.get(uri).timeout(const Duration(seconds: 15));
      if (response.statusCode == 200) {
        final decoded = json.decode(utf8.decode(response.bodyBytes));
        List<dynamic> rawList = const [];
        if (decoded is List) {
          rawList = decoded;
        } else if (decoded is Map<String, dynamic>) {
          for (final key in ['items', 'results', 'symbols', 'data']) {
            if (decoded[key] is List) {
              rawList = decoded[key] as List<dynamic>;
              break;
            }
          }
        }

        final parsed = rawList
            .whereType>()
            .map(SymbolCardData.fromJson)
            .where((e) => e.symbol.isNotEmpty)
            .toList();

        if (parsed.isNotEmpty && mounted) {
          setState(() {
            _items = parsed;
            _statusNote = 'بروزرسانی شد (${parsed.length} نماد)';
          });
          return;
        }
      }
      if (mounted) {
        setState(() {
          _statusNote = 'خطا در دریافت فایل؛ نمایش داده داخلی';
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _statusNote = 'عدم دسترسی به شبکه؛ نمایش داده داخلی';
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  List<SymbolCardData> get _visibleItems {
    return _items.where((item) {
      final q = _search.trim();
      final matchesText = q.isEmpty ||
          item.symbol.contains(q) ||
          item.name.contains(q) ||
          item.industry.contains(q);
      final matchesMoney = !_onlySmartMoney || item.smartMoneyIn;
      final matchesLiq = !_hideLowLiquidity || !item.lowLiquidity;
      return matchesText && matchesMoney && matchesLiq;
    }).toList();
  }

  @override
  Widget build(BuildContext context) {
    final list = _visibleItems;
    return Scaffold(
      appBar: AppBar(
        title: const Text('تحلیلگر جامع بورس ایران (همه نمادها)'),
        actions: [
          IconButton(
            onPressed: _isLoading ? null : _loadMarketData,
            icon: _isLoading
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.refresh),
            tooltip: 'بروزرسانی داده',
          ),
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 10, 12, 4),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  _statusNote,
                  style: const TextStyle(fontSize: 12, color: Colors.teal),
                ),
                Text(
                  'تعداد نمایشی: ${list.length}',
                  style: const TextStyle(fontSize: 12, color: Colors.grey),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: TextField(
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search),
                hintText: 'جستجوی نماد، شرکت یا صنعت...',
                border: OutlineInputBorder(),
              ),
              onChanged: (v) => setState(() => _search = v),
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: Wrap(
              spacing: 8,
              children: [
                FilterChip(
                  label: const Text('ورود پول هوشمند'),
                  selected: _onlySmartMoney,
                  onSelected: (v) => setState(() => _onlySmartMoney = v),
                ),
                FilterChip(
                  label: const Text('حذف نقدشوندگی پایین'),
                  selected: _hideLowLiquidity,
                  onSelected: (v) => setState(() => _hideLowLiquidity = v),
                ),
              ],
            ),
          ),
          const SizedBox(height: 8),
          Expanded(
            child: ListView.builder(
              itemCount: list.length,
              itemBuilder: (context, index) {
                final item = list[index];
                return Card(
                  margin:
                      const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  child: ListTile(
                    title: Text(
                      '${item.symbol} — ${item.name} (امتیاز ${item.totalScore.toStringAsFixed(1)})',
                    ),
                    subtitle: Text(
                      'پیشنهاد: ${item.actionTitle}\n'
                      'تکنیکال: ${item.techScore.toStringAsFixed(1)} | تابلو: ${item.tabloScore.toStringAsFixed(1)} | بنیاد: ${item.fundaScore.toStringAsFixed(1)} | RSI: ${item.rsi.toStringAsFixed(1)}',
                    ),
                    isThreeLine: true,
                    trailing: const Icon(Icons.chevron_left),
                    onTap: () => _showDetails(context, item),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  void _showDetails(BuildContext context, SymbolCardData item) {
    showModalBottomSheet(
      context: context,
      builder: (_) => Directionality(
        textDirection: TextDirection.rtl,
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '${item.symbol} (${item.industry})',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              Text(
                'پیشنهاد اقدام: ${item.actionTitle}',
                style: const TextStyle(fontWeight: FontWeight.bold),
              ),
              Text('محدوده پیشنهادی: ${item.entryZone}'),
              Text('حد ضرر پیشنهادی: ${item.stopLossText}'),
              Text('وضعیت نقدشوندگی: ${item.liquidityText}'),
              const SizedBox(height: 10),
              Text(item.summary),
              const SizedBox(height: 12),
              const Text(
                'هشدار: این ابزار صرفاً جهت کمک به تحلیل و مدیریت ریسک است و توصیه قطعی خرید یا فروش نیست.',
                style: TextStyle(fontSize: 12, color: Colors.grey),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
