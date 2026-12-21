import 'package:material_ui/material_ui.dart';

import 'main.dart' show loadMobileModel;
import 'services/prediction_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Eğitilmiş mobil modelin yüklenmesi
  final model = await loadMobileModel();

  runApp(BenchmarkApp(model: model));
}

class BenchmarkApp extends StatelessWidget {
  final Map<String, dynamic> model;

  const BenchmarkApp({super.key, required this.model});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,

      theme: ThemeData.dark(),

      home: BenchmarkScreen(model: model),
    );
  }
}

class BenchmarkScreen extends StatefulWidget {
  final Map<String, dynamic> model;

  const BenchmarkScreen({super.key, required this.model});

  @override
  State<BenchmarkScreen> createState() => _BenchmarkScreenState();
}

class _BenchmarkScreenState extends State<BenchmarkScreen> {
  String _result = 'Ölçüm henüz yapılmadı.';

  // Performans ölçümü
  void _runBenchmark() {
    try {
      final service = PredictionService(widget.model);

      // Test aracının özellikleri
      final inputs = <String, double>{
        'engine_size_cc': 1600.0,
        'horsepower': 90.0,
        'weight_kg': 1250.0,
        'cylinders': 4.0,
      };

      // Isınma işlemleri
      const warmupCount = 100;

      for (int i = 0; i < warmupCount; i++) {
        service.predict(inputs);
      }

      // Ölçülecek tahmin sayısı
      const iterationCount = 1000;

      double predictionSum = 0.0;

      // Kronometrenin başlatılması
      final stopwatch = Stopwatch()..start();

      // Tahmin işleminin 1000 kez çalıştırılması
      for (int i = 0; i < iterationCount; i++) {
        predictionSum += service.predict(inputs);
      }

      // Kronometrenin durdurulması
      stopwatch.stop();

      // Toplam süre (milisaniye)
      final totalMs = stopwatch.elapsedMicroseconds / 1000.0;

      // Ortalama tahmin süresi
      final averageMs = totalMs / iterationCount;

      // Ortalama tahmin sonucu
      final averagePrediction = predictionSum / iterationCount;

      // Sonuçların ekrana aktarılması
      setState(() {
        _result =
            'Model: ${widget.model['model_name']}\n\n'
            'Isınma sayısı: $warmupCount\n\n'
            'Tahmin sayısı: $iterationCount\n\n'
            'Toplam süre: '
            '${totalMs.toStringAsFixed(4)} ms\n\n'
            'Ortalama tahmin süresi: '
            '${averageMs.toStringAsFixed(6)} ms\n\n'
            'Ortalama tahmin: '
            '${averagePrediction.toStringAsFixed(4)} '
            'L/100 km';
      });
    } catch (error) {
      setState(() {
        _result = 'Ölçüm hatası: $error';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('FuelPredict Benchmark')),

      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),

          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,

            children: [
              const Icon(Icons.speed, size: 80, color: Colors.blueAccent),

              const SizedBox(height: 20),

              const Text(
                'Mobil Tahmin Performansı',

                textAlign: TextAlign.center,

                style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
              ),

              const SizedBox(height: 20),

              const Text(
                'Makine öğrenmesi modeli 1000 kez '
                'çalıştırılarak ortalama hesaplama '
                'süresi ölçülecektir.',

                textAlign: TextAlign.center,
              ),

              const SizedBox(height: 24),

              ElevatedButton.icon(
                onPressed: _runBenchmark,

                icon: const Icon(Icons.play_arrow),

                label: const Text('Ölçümü Başlat'),
              ),

              const SizedBox(height: 24),

              Card(
                child: Padding(
                  padding: const EdgeInsets.all(20),

                  child: SelectableText(
                    _result,

                    style: const TextStyle(fontSize: 17),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
