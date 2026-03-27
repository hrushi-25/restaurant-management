import 'package:flutter/material.dart';
import '../services/api_service.dart';

class BillingScreen extends StatefulWidget {
  const BillingScreen({super.key});

  @override
  State<BillingScreen> createState() => _BillingScreenState();
}

class _BillingScreenState extends State<BillingScreen> {
  Map<String, dynamic>? order;
  String paymentMethod = 'cash';
  bool processing = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    order = ModalRoute.of(context)?.settings.arguments as Map<String, dynamic>?;
  }

  Future<void> checkout() async {
    if (order == null) return;
    setState(() => processing = true);

    final result = await ApiService.checkout(order!['id'], paymentMethod);

    setState(() => processing = false);

    if (result != null && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('✅ Checked out! Total: ₹${result['total']}'), backgroundColor: const Color(0xFF00B894)),
      );
      Navigator.pushReplacementNamed(context, '/tables');
    }
  }

  @override
  Widget build(BuildContext context) {
    if (order == null) {
      return Scaffold(appBar: AppBar(title: const Text('Billing')),
        body: const Center(child: Text('No order selected')));
    }

    final items = order!['items'] as List<dynamic>;
    final subtotal = order!['subtotal'] as num;
    final gst = order!['gst_amount'] as num;
    final total = order!['total'] as num;

    return Scaffold(
      appBar: AppBar(title: Text('💳 Bill - Table ${order!['table_number']}', style: const TextStyle(fontWeight: FontWeight.w700))),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Items
            ...items.map((i) => Container(
              margin: const EdgeInsets.only(bottom: 8),
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: const Color(0xFF1A1A2E),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.white.withOpacity(0.08)),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(i['menu_item_name'], style: const TextStyle(fontWeight: FontWeight.w600)),
                    Text('x${i['quantity']} @ ₹${i['price']}', style: TextStyle(fontSize: 12, color: Colors.white54)),
                  ]),
                  Text('₹${i['total']}', style: const TextStyle(fontWeight: FontWeight.w700)),
                ],
              ),
            )),

            const Divider(color: Colors.white24, height: 32),
            _row('Subtotal', '₹$subtotal'),
            _row('GST (5%)', '₹$gst'),
            const Divider(color: Colors.white24),
            _row('Total', '₹$total', bold: true, size: 20),

            const SizedBox(height: 24),
            const Text('Payment Method', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
            const SizedBox(height: 12),
            Row(
              children: [
                _paymentChip('💵', 'Cash', 'cash'),
                const SizedBox(width: 8),
                _paymentChip('📱', 'UPI', 'upi'),
                const SizedBox(width: 8),
                _paymentChip('💳', 'Card', 'card'),
              ],
            ),

            const SizedBox(height: 32),
            SizedBox(
              width: double.infinity,
              height: 52,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF00B894)),
                onPressed: processing ? null : checkout,
                child: processing
                    ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                    : const Text('✅ Complete Checkout', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _row(String label, String value, {bool bold = false, double size = 14}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: TextStyle(color: bold ? Colors.white : Colors.white54, fontWeight: bold ? FontWeight.w800 : FontWeight.normal, fontSize: size)),
          Text(value, style: TextStyle(fontWeight: bold ? FontWeight.w800 : FontWeight.w600, fontSize: size)),
        ],
      ),
    );
  }

  Widget _paymentChip(String icon, String label, String method) {
    final selected = paymentMethod == method;
    return Expanded(
      child: GestureDetector(
        onTap: () => setState(() => paymentMethod = method),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: selected ? const Color(0xFF6C5CE7).withOpacity(0.2) : Colors.white.withOpacity(0.05),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: selected ? const Color(0xFF6C5CE7) : Colors.white.withOpacity(0.1), width: 2),
          ),
          child: Column(children: [
            Text(icon, style: const TextStyle(fontSize: 24)),
            const SizedBox(height: 4),
            Text(label, style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: selected ? const Color(0xFFA29BFE) : Colors.white54)),
          ]),
        ),
      ),
    );
  }
}
