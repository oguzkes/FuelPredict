import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:fuelpredict/main.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Mobil model JSON dosyasi okunabiliyor', () async {
    final model = await loadMobileModel();

    expect(model['project_name'], 'FuelPredict');

    expect(model['schema_version'], 1);

    expect(model['training_samples'], 313);

    expect(model['test_samples'], 79);

    expect(model['feature_columns'].length, model['feature_count']);

    expect(model['coefficients'].length, model['powers'].length);
  });

  test('Python model test kayitlari okunabiliyor', () async {
    final file = File('test/fixtures/mobile_model_test_cases.json');

    final content = await file.readAsString();

    final cases = jsonDecode(content) as List<dynamic>;

    expect(cases.length, 5);

    for (final item in cases) {
      expect(item['inputs'], isA<Map>());

      expect(item['expected_prediction'], isA<num>());
    }
  });
}
