import 'package:flutter/material.dart';
import '../services/api_service.dart';

class MenuScreen extends StatefulWidget {
  const MenuScreen({super.key});

  @override
  State<MenuScreen> createState() => _MenuScreenState();
}

class _MenuScreenState extends State<MenuScreen> {
  List<dynamic> menuItems = [];
  Map<String, Map<String, dynamic>> cart = {};
  String selectedCategory = 'all';
  bool loading = true;
  Map<String, dynamic>? selectedTable;

  final categories = ['all', 'veg', 'non-veg', 'drinks', 'desserts', 'starters'];
  final categoryIcons = {'all': '🍽️', 'veg': '🥬', 'non-veg': '🍗', 'drinks': '🥤', 'desserts': '🍰', 'starters': '🥟'};

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    selectedTable = ModalRoute.of(context)?.settings.arguments as Map<String, dynamic>?;
    loadMenu();
  }

  Future<void> loadMenu() async {
    setState(() => loading = true);
    menuItems = await ApiService.getMenu();
    setState(() => loading = false);
  }

  List<dynamic> get filteredItems =>
      selectedCategory == 'all' ? menuItems : menuItems.where((i) => i['category'] == selectedCategory).toList();

  double get subtotal => cart.values.fold(0.0, (s, i) => s + (i['price'] as num) * (i['qty'] as int));
  double get gst => subtotal * 0.05;
  double get total => subtotal + gst;
  int get itemCount => cart.values.fold(0, (s, i) => s + (i['qty'] as int));

  void addToCart(Map<String, dynamic> item) {
    setState(() {
      final id = item['id'];
      if (cart.containsKey(id)) {
        cart[id]!['qty'] = (cart[id]!['qty'] as int) + 1;
      } else {
        cart[id] = {'id': id, 'name': item['name'], 'price': item['price'], 'qty': 1, 'icon': item['image_url']};
      }
    });
  }

  void removeFromCart(String id) {
    setState(() {
      if (cart.containsKey(id)) {
        cart[id]!['qty'] = (cart[id]!['qty'] as int) - 1;
        if ((cart[id]!['qty'] as int) <= 0) cart.remove(id);
      }
    });
  }

  Future<void> placeOrder() async {
    if (cart.isEmpty || selectedTable == null) return;

    final items = cart.entries.map((e) => {
      return {'menu_item_id': e.key, 'quantity': e.value['qty'], 'notes': ''};
    }).toList();

    final order = await ApiService.createOrder(selectedTable!['id'], items);

    if (order != null && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('✅ Order #${order['id']} placed!'), backgroundColor: const Color(0xFF00B894)),
      );
      Navigator.pushReplacementNamed(context, '/tables');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('📜 Menu ${selectedTable != null ? "- Table ${selectedTable!['number']}" : ""}',
            style: const TextStyle(fontWeight: FontWeight.w700)),
      ),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                // Category tabs
                SizedBox(
                  height: 50,
                  child: ListView.builder(
                    scrollDirection: Axis.horizontal,
                    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                    itemCount: categories.length,
                    itemBuilder: (_, i) {
                      final cat = categories[i];
                      final isSelected = selectedCategory == cat;
                      return Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 4),
                        child: ChoiceChip(
                          label: Text('${categoryIcons[cat]} ${cat.toUpperCase()}'),
                          selected: isSelected,
                          selectedColor: const Color(0xFF6C5CE7),
                          backgroundColor: Colors.white.withOpacity(0.07),
                          onSelected: (_) => setState(() => selectedCategory = cat),
                        ),
                      );
                    },
                  ),
                ),

                // Menu items
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.all(12),
                    itemCount: filteredItems.length,
                    itemBuilder: (_, i) {
                      final item = filteredItems[i];
                      final inCart = cart[item['id']];
                      return Container(
                        margin: const EdgeInsets.only(bottom: 8),
                        decoration: BoxDecoration(
                          color: const Color(0xFF1A1A2E),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.white.withOpacity(0.08)),
                        ),
                        child: ListTile(
                          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                          leading: Text(item['image_url'] ?? '🍽️', style: const TextStyle(fontSize: 32)),
                          title: Text(item['name'], style: const TextStyle(fontWeight: FontWeight.w600)),
                          subtitle: Text('₹${item['price']}', style: const TextStyle(color: Color(0xFF00B894), fontWeight: FontWeight.w700)),
                          trailing: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              if (inCart != null) ...[
                                IconButton(
                                  icon: const Icon(Icons.remove_circle_outline, size: 22),
                                  onPressed: () => removeFromCart(item['id']),
                                ),
                                Text('${inCart['qty']}', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                              ],
                              IconButton(
                                icon: const Icon(Icons.add_circle, color: Color(0xFF6C5CE7), size: 28),
                                onPressed: () => addToCart(item),
                              ),
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                ),

                // Cart summary
                if (cart.isNotEmpty)
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1A1A2E),
                      border: Border(top: BorderSide(color: Colors.white.withOpacity(0.1))),
                    ),
                    child: Column(
                      children: [
                        Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                          Text('Subtotal', style: TextStyle(color: Colors.white54)),
                          Text('₹${subtotal.toStringAsFixed(0)}'),
                        ]),
                        Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                          Text('GST (5%)', style: TextStyle(color: Colors.white54)),
                          Text('₹${gst.toStringAsFixed(0)}'),
                        ]),
                        const Divider(color: Colors.white24),
                        Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                          Text('Total ($itemCount items)', style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 18)),
                          Text('₹${total.toStringAsFixed(0)}', style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 18)),
                        ]),
                        const SizedBox(height: 12),
                        SizedBox(
                          width: double.infinity,
                          height: 48,
                          child: ElevatedButton(
                            style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF00B894)),
                            onPressed: placeOrder,
                            child: const Text('✅ Place Order', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
    );
  }
}
