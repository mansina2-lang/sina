import 'package:flutter/material.dart';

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
}

const List<SymbolCardData> kMarketItems = [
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
  String _search = '';
  bool _onlySmartMoney = false;
  bool _hideLowLiquidity = true;

  List<SymbolCardData> get _visibleItems {
    return kMarketItems.where((item) {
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
      ),
      body: Column(
        children: [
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
                        '${item.symbol} — ${item.name} (امتیاز ${item.totalScore})'),
                    subtitle: Text(
                      'پیشنهاد: ${item.actionTitle}\n'
                      'تکنیکال: ${item.techScore} | تابلو: ${item.tabloScore} | بنیاد: ${item.fundaScore} | RSI: ${item.rsi}',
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
              Text('${item.symbol} (${item.industry})',
                  style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 8),
              Text('پیشنهاد اقدام: ${item.actionTitle}',
                  style: const TextStyle(fontWeight: FontWeight.bold)),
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
