import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:fuelpredict/main.dart';
import 'package:fuelpredict/services/prediction_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late Map<String, dynamic> model;
  late PredictionService service;
  late List<dynamic> testCases;

  // Test araç bilgilerini double türüne dönüştür
  Map<String, double> getInputs(dynamic testCase) {
    final rawInputs = Map<String, dynamic>.from(testCase['inputs']);

    return rawInputs.map(
      (key, value) => MapEntry(key, (value as num).toDouble()),
    );
  }

  // Testlerden önce model ve kayıtları yükle
  setUpAll(() async {
    model = await loadMobileModel();

    service = PredictionService(model);

    final file = File('test/fixtures/mobile_model_test_cases.json');

    final content = await file.readAsString();

    testCases = jsonDecode(content) as List<dynamic>;
  });

  // Test 1: Python ve Dart tahmin karşılaştırması
  test('Python ve Dart tahminleri uyumlu', () {
    expect(testCases.length, 5);

    double maxDifference = 0.0;

    for (int i = 0; i < testCases.length; i++) {
      final testCase = testCases[i];

      final inputs = getInputs(testCase);

      // Python modelinin beklenen tahmini
      final expected = (testCase['expected_prediction'] as num).toDouble();

      // Dart modelinin tahmini
      final actual = service.predict(inputs);

      // İki tahmin arasındaki mutlak fark
      final difference = (actual - expected).abs();

      if (difference > maxDifference) {
        maxDifference = difference;
      }

      // Sayısal karşılaştırma toleransı
      final tolerance = 1e-8 + 1e-9 * expected.abs();

      expect(
        actual,
        closeTo(expected, tolerance),
        reason: 'Test aracı ${i + 1} uyumsuz.',
      );

      debugPrint(
        'Arac ${i + 1}: '
        'Python=${expected.toStringAsFixed(10)}, '
        'Dart=${actual.toStringAsFixed(10)}, '
        'Fark=${difference.toStringAsFixed(12)}',
      );
    }

    debugPrint(
      'En buyuk tahmin farki: '
      '${maxDifference.toStringAsFixed(12)}',
    );
  });

  // Test 2: Eksik giriş kontrolü
  test('Eksik girişler reddediliyor', () {
    final inputs = getInputs(testCases.first);

    inputs.remove(inputs.keys.first);

    expect(() => service.predict(inputs), throwsArgumentError);
  });

  // Test 3: Sıfır değer kontrolü
  test('Sıfır değerler reddediliyor', () {
    final inputs = getInputs(testCases.first);

    inputs['weight_kg'] = 0.0;

    expect(() => service.predict(inputs), throwsArgumentError);
  });

  // Test 4: Eğitim aralığı kontrolü
  test('Eğitim aralığı dışı değerler reddediliyor', () {
    final inputs = getInputs(testCases.first);

    final maxWeight = (model['input_ranges']['weight_kg']['max'] as num)
        .toDouble();

    inputs['weight_kg'] = maxWeight + 1000.0;

    expect(() => service.predict(inputs), throwsArgumentError);
  });

  // Test 5: Geçersiz sayısal değer kontrolü
  test('NaN değerleri reddediliyor', () {
    final inputs = getInputs(testCases.first);

    inputs['weight_kg'] = double.nan;

    expect(() => service.predict(inputs), throwsArgumentError);
  });
}
