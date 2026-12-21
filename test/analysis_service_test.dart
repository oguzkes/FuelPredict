import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:fuelpredict/main.dart';
import 'package:fuelpredict/services/analysis_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  // Test 1: Model karşılaştırma verileri
  test('Model karsilastirma sonuclari uyumlu', () async {
    final comparison = await AnalysisService.loadComparison();

    final mobileModel = await loadMobileModel();

    final models = comparison['models'] as List;

    // Üç model bulunmalı
    expect(models.length, 3);

    // Seçim kriteri RMSE olmalı
    expect(comparison['selection_metric'], 'cv_rmse');

    // Model isimleri kontrol edilmeli
    final names = models.map((item) => item['model']).toSet();

    expect(names, {
      'Simple Linear Regression',
      'Multiple Linear Regression',
      'Polynomial Regression',
    });

    // Seçilen model aynı olmalı
    expect(comparison['selected_model'], mobileModel['model_name']);

    // RMSE sıralaması kontrol edilmeli
    for (int i = 1; i < models.length; i++) {
      final previous = (models[i - 1]['rmse'] as num).toDouble();

      final current = (models[i]['rmse'] as num).toDouble();

      expect(current, greaterThanOrEqualTo(previous));
    }

    // Seçilen model en düşük RMSE'ye sahip olmalı
    final selected = models.firstWhere(
      (item) => item['model'] == comparison['selected_model'],
    );

    expect(
      selected['rmse'],
      closeTo((models.first['rmse'] as num).toDouble(), 1e-10),
    );

    // Sayısal metrikler kontrol edilmeli
    for (final model in models) {
      expect(model['cv_folds'], 5);

      for (final metric in ['mae', 'mse', 'rmse', 'r2', 'rmse_std']) {
        expect(model[metric], isA<num>());

        expect((model[metric] as num).isFinite, isTrue);
      }
    }
  });

  // Test 2: Grafik dosyalarının okunması
  test('Uc performans grafigi okunabiliyor', () async {
    final graphPaths = [
      AnalysisService.rmseGraph,
      AnalysisService.r2Graph,
      AnalysisService.predictionGraph,
    ];

    for (final path in graphPaths) {
      final data = await rootBundle.load(path);

      expect(data.lengthInBytes, greaterThan(8));

      // PNG dosya imzasının kontrol edilmesi
      expect(List.generate(8, (index) => data.getUint8(index)), [
        137,
        80,
        78,
        71,
        13,
        10,
        26,
        10,
      ]);
    }
  });
}
