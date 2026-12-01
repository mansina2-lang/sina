import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/market_models.dart';

class MarketService {
  static const String _jsonUrl =
      'https://raw.githubusercontent.com/mansina2-lang/sina/main/market_data.json';
  static const String _watchlistKey = 'sina_watchlist_symbols_v1';

  Future<MarketPayload> fetchMarketData() async {
    final uri = Uri.parse('$_jsonUrl?t=${DateTime.now().millisecondsSinceEpoch}');
    final response = await http.get(uri).timeout(const Duration(seconds: 25));
    if (response.statusCode != 200) {
      throw Exception('خطا در دریافت market_data.json (کد ${response.statusCode})');
    }
    final decoded = json.decode(utf8.decode(response.bodyBytes));
    if (decoded is! Map<String, dynamic>) {
      throw Exception('ساختار فایل market_data.json معتبر نیست');
    }
    return MarketPayload.fromJson(decoded);
  }

  Future<Set<String>> loadWatchlist() async {
    final prefs = await SharedPreferences.getInstance();
    final list = prefs.getStringList(_watchlistKey) ?? const [];
    return list.toSet();
  }

  Future<Set<String>> toggleWatchlist(String symbol) async {
    final prefs = await SharedPreferences.getInstance();
    final current = (prefs.getStringList(_watchlistKey) ?? const []).toSet();
    if (current.contains(symbol)) {
      current.remove(symbol);
    } else {
      current.add(symbol);
    }
    await prefs.setStringList(_watchlistKey, current.toList());
    return current;
  }
}
