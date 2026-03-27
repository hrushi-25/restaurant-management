import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class ApiService {
  static const String baseUrl = 'http://10.0.2.2:8000'; // Android emulator localhost
  static String? _token;
  static Map<String, dynamic>? _currentUser;

  static Map<String, dynamic>? get currentUser => _currentUser;
  static String? get token => _token;

  static Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('token');
    final userJson = prefs.getString('user');
    if (userJson != null) _currentUser = jsonDecode(userJson);
  }

  static Future<Map<String, String>> _headers() async {
    return {
      'Content-Type': 'application/json',
      if (_token != null) 'Authorization': 'Bearer $_token',
    };
  }

  // Auth
  static Future<Map<String, dynamic>?> login(String email, String password) async {
    final res = await http.post(
      Uri.parse('$baseUrl/api/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    if (res.statusCode == 200) {
      final data = jsonDecode(res.body);
      _token = data['access_token'];
      _currentUser = data['user'];
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('token', _token!);
      await prefs.setString('user', jsonEncode(_currentUser));
      return data;
    }
    return null;
  }

  static Future<void> logout() async {
    _token = null;
    _currentUser = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
    await prefs.remove('user');
  }

  // Menu
  static Future<List<dynamic>> getMenu({String? category}) async {
    final query = category != null ? '?category=$category' : '';
    final res = await http.get(Uri.parse('$baseUrl/api/menu$query'), headers: await _headers());
    return res.statusCode == 200 ? jsonDecode(res.body) : [];
  }

  // Tables
  static Future<List<dynamic>> getTables() async {
    final res = await http.get(Uri.parse('$baseUrl/api/tables'), headers: await _headers());
    return res.statusCode == 200 ? jsonDecode(res.body) : [];
  }

  // Orders
  static Future<Map<String, dynamic>?> createOrder(String tableId, List<Map<String, dynamic>> items) async {
    final res = await http.post(
      Uri.parse('$baseUrl/api/orders'),
      headers: await _headers(),
      body: jsonEncode({'table_id': tableId, 'items': items, 'waiter_id': _currentUser?['id'] ?? ''}),
    );
    return res.statusCode == 200 ? jsonDecode(res.body) : null;
  }

  static Future<List<dynamic>> getActiveOrders() async {
    final res = await http.get(Uri.parse('$baseUrl/api/orders/active'), headers: await _headers());
    return res.statusCode == 200 ? jsonDecode(res.body) : [];
  }

  static Future<bool> updateOrderStatus(String orderId, String status) async {
    final res = await http.put(
      Uri.parse('$baseUrl/api/orders/$orderId/status'),
      headers: await _headers(),
      body: jsonEncode({'status': status}),
    );
    return res.statusCode == 200;
  }

  // Billing
  static Future<Map<String, dynamic>?> checkout(String orderId, String paymentMethod,
      {String? discountType, double discountValue = 0}) async {
    final res = await http.post(
      Uri.parse('$baseUrl/api/billing/checkout'),
      headers: await _headers(),
      body: jsonEncode({
        'order_id': orderId,
        'payment_method': paymentMethod,
        'discount_type': discountType,
        'discount_value': discountValue,
      }),
    );
    return res.statusCode == 200 ? jsonDecode(res.body) : null;
  }
}
