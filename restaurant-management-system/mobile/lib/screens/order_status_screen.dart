import 'dart:async';
import 'package:flutter/material.dart';
import '../services/api_service.dart';

class OrderStatusScreen extends StatefulWidget {
  const OrderStatusScreen({super.key});

  @override
  State<OrderStatusScreen> createState() => _OrderStatusScreenState();
}

class _OrderStatusScreenState extends State<OrderStatusScreen> {
  List<dynamic> orders = [];
  bool loading = true;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    loadOrders();
    _timer = Timer.periodic(const Duration(seconds: 10), (_) => loadOrders());
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> loadOrders() async {
    final data = await ApiService.getActiveOrders();
    if (mounted) setState(() { orders = data; loading = false; });
  }

  Color _statusColor(String status) {
    switch (status) {
      case 'pending': return const Color(0xFFFDCB6E);
      case 'preparing': return const Color(0xFF74B9FF);
      case 'ready': return const Color(0xFF00B894);
      case 'served': return const Color(0xFF6C5CE7);
      default: return Colors.white54;
    }
  }

  String _statusIcon(String status) {
    switch (status) {
      case 'pending': return '⏳';
      case 'preparing': return '🍳';
      case 'ready': return '✅';
      case 'served': return '🍽️';
      default: return '📋';
    }
  }

  Future<void> updateStatus(String orderId, String newStatus) async {
    final success = await ApiService.updateOrderStatus(orderId, newStatus);
    if (success) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('✅ Order #$orderId → ${newStatus.toUpperCase()}'), backgroundColor: const Color(0xFF00B894)),
      );
      loadOrders();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('👨‍🍳 Kitchen Orders', style: TextStyle(fontWeight: FontWeight.w700)),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: loadOrders),
          IconButton(icon: const Icon(Icons.logout), onPressed: () async {
            await ApiService.logout();
            Navigator.pushReplacementNamed(context, '/login');
          }),
        ],
      ),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : orders.isEmpty
              ? Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                  const Text('🍳', style: TextStyle(fontSize: 64)),
                  const SizedBox(height: 16),
                  Text('No active orders', style: TextStyle(fontSize: 18, color: Colors.white54)),
                  const SizedBox(height: 8),
                  Text('Orders will appear here in real-time', style: TextStyle(fontSize: 13, color: Colors.white38)),
                ]))
              : RefreshIndicator(
                  onRefresh: loadOrders,
                  child: ListView.builder(
                    padding: const EdgeInsets.all(12),
                    itemCount: orders.length,
                    itemBuilder: (_, i) {
                      final o = orders[i];
                      final items = o['items'] as List<dynamic>;
                      final status = o['status'] as String;
                      return Container(
                        margin: const EdgeInsets.only(bottom: 12),
                        decoration: BoxDecoration(
                          color: const Color(0xFF1A1A2E),
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: _statusColor(status).withOpacity(0.3)),
                        ),
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                              Text('#${o['id']} - Table ${o['table_number']}',
                                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                                decoration: BoxDecoration(
                                  color: _statusColor(status).withOpacity(0.15),
                                  borderRadius: BorderRadius.circular(20),
                                ),
                                child: Text('${_statusIcon(status)} ${status.toUpperCase()}',
                                    style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: _statusColor(status))),
                              ),
                            ]),
                            const Divider(color: Colors.white12, height: 20),
                            ...items.map((item) => Padding(
                              padding: const EdgeInsets.symmetric(vertical: 3),
                              child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                                Text('${item['menu_item_name']}', style: const TextStyle(fontSize: 14)),
                                Text('x${item['quantity']}', style: TextStyle(color: Colors.white54, fontWeight: FontWeight.w600)),
                              ]),
                            )),
                            if (items.any((i) => (i['notes'] ?? '').isNotEmpty))
                              Padding(
                                padding: const EdgeInsets.only(top: 8),
                                child: Text('📝 ${items.where((i) => (i['notes'] ?? '').isNotEmpty).map((i) => i['notes']).join(', ')}',
                                    style: TextStyle(fontSize: 12, color: Colors.orangeAccent)),
                              ),
                            const SizedBox(height: 12),
                            Row(
                              children: [
                                if (status == 'pending')
                                  Expanded(
                                    child: ElevatedButton(
                                      style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF0984E3)),
                                      onPressed: () => updateStatus(o['id'], 'preparing'),
                                      child: const Text('🍳 Start Preparing'),
                                    ),
                                  ),
                                if (status == 'preparing')
                                  Expanded(
                                    child: ElevatedButton(
                                      style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF00B894)),
                                      onPressed: () => updateStatus(o['id'], 'ready'),
                                      child: const Text('✅ Mark Ready'),
                                    ),
                                  ),
                              ],
                            ),
                          ],
                        ),
                      );
                    },
                  ),
                ),
    );
  }
}
