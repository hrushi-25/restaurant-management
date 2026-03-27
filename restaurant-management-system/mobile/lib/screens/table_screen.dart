import 'package:flutter/material.dart';
import '../services/api_service.dart';

class TableScreen extends StatefulWidget {
  const TableScreen({super.key});

  @override
  State<TableScreen> createState() => _TableScreenState();
}

class _TableScreenState extends State<TableScreen> {
  List<dynamic> tables = [];
  bool loading = true;

  @override
  void initState() {
    super.initState();
    loadTables();
  }

  Future<void> loadTables() async {
    setState(() => loading = true);
    tables = await ApiService.getTables();
    setState(() => loading = false);
  }

  Color _statusColor(String status) {
    switch (status) {
      case 'occupied': return const Color(0xFFFDCB6E);
      case 'reserved': return const Color(0xFF0984E3);
      default: return const Color(0xFF00B894);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('🪑 Select Table', style: TextStyle(fontWeight: FontWeight.w700)),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: loadTables),
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await ApiService.logout();
              Navigator.pushReplacementNamed(context, '/login');
            },
          ),
        ],
      ),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: loadTables,
              child: GridView.builder(
                padding: const EdgeInsets.all(16),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 2, crossAxisSpacing: 12, mainAxisSpacing: 12, childAspectRatio: 1.1,
                ),
                itemCount: tables.length,
                itemBuilder: (context, index) {
                  final t = tables[index];
                  final isAvailable = t['status'] == 'available';
                  return GestureDetector(
                    onTap: isAvailable ? () {
                      Navigator.pushNamed(context, '/menu', arguments: t);
                    } : null,
                    child: Container(
                      decoration: BoxDecoration(
                        color: const Color(0xFF1A1A2E),
                        borderRadius: BorderRadius.circular(16),
                        border: Border.all(color: _statusColor(t['status']).withOpacity(0.4)),
                      ),
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text('🪑', style: const TextStyle(fontSize: 36)),
                          const SizedBox(height: 8),
                          Text('Table ${t['number']}',
                              style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
                          const SizedBox(height: 4),
                          Text('${t['capacity']} seats',
                              style: TextStyle(fontSize: 12, color: Colors.white54)),
                          const SizedBox(height: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                            decoration: BoxDecoration(
                              color: _statusColor(t['status']).withOpacity(0.15),
                              borderRadius: BorderRadius.circular(20),
                            ),
                            child: Text(
                              t['status'].toString().toUpperCase(),
                              style: TextStyle(fontSize: 11, fontWeight: FontWeight.w600,
                                  color: _statusColor(t['status'])),
                            ),
                          ),
                        ],
                      ),
                    ),
                  );
                },
              ),
            ),
    );
  }
}
