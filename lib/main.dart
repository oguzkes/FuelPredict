import 'dart:convert';

import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

import 'theme/app_theme.dart';

import 'screens/prediction_screen.dart';
import 'screens/analysis_screen.dart';
import 'screens/about_screen.dart';

// Uygulamanın başlangıç noktası
void main() {
  runApp(const FuelPredictApp());
}

// Mobil modelin yüklenmesi
Future<Map<String, dynamic>> loadMobileModel() async {
  final jsonString = await rootBundle.loadString('assets/mobile_model.json');

  return jsonDecode(jsonString) as Map<String, dynamic>;
}

// Ana uygulama
class FuelPredictApp extends StatelessWidget {
  const FuelPredictApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'FuelPredict',

      debugShowCheckedModeBanner: false,

      theme: AppTheme.darkTheme,

      home: const HomeScreen(),
    );
  }
}

// Ana ekran ve navigasyon
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  // Seçilen ekran
  int _selectedIndex = 0;

  // Mobil model bilgileri
  late final Future<Map<String, dynamic>> _modelFuture;

  // Ekran başlıkları
  final List<String> _titles = ['FuelPredict', 'Model Analizi', 'Hakkında'];

  @override
  void initState() {
    super.initState();

    _modelFuture = loadMobileModel();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<Map<String, dynamic>>(
      future: _modelFuture,

      builder: (context, snapshot) {
        // Model yüklenirken
        if (snapshot.connectionState != ConnectionState.done) {
          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        }

        // Model yükleme hatası
        if (snapshot.hasError || !snapshot.hasData) {
          return const Scaffold(
            body: Center(child: Text('Mobil model yüklenemedi.')),
          );
        }

        final model = snapshot.data!;

        // Uygulamanın ekranları
        final screens = [
          PredictionScreen(model: model),

          AnalysisScreen(model: model),

          AboutScreen(model: model),
        ];

        return Scaffold(
          appBar: AppBar(title: Text(_titles[_selectedIndex])),

          // Seçilen ekranın gösterilmesi
          body: SafeArea(
            child: IndexedStack(index: _selectedIndex, children: screens),
          ),

          // Alt navigasyon menüsü
          bottomNavigationBar: NavigationBar(
            selectedIndex: _selectedIndex,

            onDestinationSelected: (index) {
              FocusScope.of(context).unfocus();

              setState(() {
                _selectedIndex = index;
              });
            },

            destinations: const [
              NavigationDestination(
                icon: Icon(Icons.home_outlined),

                selectedIcon: Icon(Icons.home),

                label: 'Tahmin',
              ),

              NavigationDestination(
                icon: Icon(Icons.bar_chart_outlined),

                selectedIcon: Icon(Icons.bar_chart),

                label: 'Analiz',
              ),

              NavigationDestination(
                icon: Icon(Icons.info_outline),

                selectedIcon: Icon(Icons.info),

                label: 'Hakkında',
              ),
            ],
          ),
        );
      },
    );
  }
}
