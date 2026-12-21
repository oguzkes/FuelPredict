class PredictionService {
  // JSON dosyasından gelen model bilgileri
  final Map<String, dynamic> model;

  // Constructor
  PredictionService(this.model);

  // JSON sayılarını double listesine dönüştürme
  List<double> _toDoubleList(dynamic values) {
    return (values as List).map((value) => (value as num).toDouble()).toList();
  }

  // Yakıt tüketimi tahmin fonksiyonu
  double predict(Map<String, double> inputs) {
    // Modelin giriş özellikleri
    final features = List<String>.from(model['feature_columns']);

    // Regresyon katsayıları
    final coefficients = _toDoubleList(model['coefficients']);

    // Sabit terim
    final intercept = (model['intercept'] as num).toDouble();

    // Standardizasyon parametreleri
    final means = _toDoubleList(model['scaler_mean']);

    final scales = _toDoubleList(model['scaler_scale']);

    // Polinom özelliklerinin üsleri
    final powers = (model['powers'] as List)
        .map((row) => List<int>.from(row as List))
        .toList();

    // Eğitim verilerindeki giriş sınırları
    final inputRanges = Map<String, dynamic>.from(model['input_ranges']);

    // Model parametrelerinin kontrol edilmesi
    if (features.isEmpty ||
        means.length != features.length ||
        scales.length != features.length ||
        coefficients.length != powers.length ||
        coefficients.isEmpty ||
        powers.any((row) => row.length != features.length)) {
      throw StateError('Model parametreleri uyumsuz.');
    }

    // Giriş özelliklerinin kontrol edilmesi
    if (inputs.length != features.length ||
        features.any((feature) => !inputs.containsKey(feature))) {
      throw ArgumentError('Giriş özellikleri eksik veya uyumsuz.');
    }

    // Standardize edilmiş özellikler
    final List<double> standardizedValues = [];

    for (int i = 0; i < features.length; i++) {
      final feature = features[i];

      final value = inputs[feature]!;

      final limits = Map<String, dynamic>.from(inputRanges[feature]);

      // Geçersiz sayı kontrolü
      if (!value.isFinite || value <= 0) {
        throw ArgumentError('Geçersiz giriş: $feature');
      }

      // Eğitim aralığı kontrolü
      final minValue = (limits['min'] as num).toDouble();

      final maxValue = (limits['max'] as num).toDouble();

      if (value < minValue || value > maxValue) {
        throw ArgumentError('Eğitim aralığı dışında: $feature');
      }

      // Silindir sayısı kontrolü
      if (feature == 'cylinders') {
        final allowedValues = limits['allowed_values'] as List;

        if (!allowedValues.contains(value)) {
          throw ArgumentError('Geçersiz silindir sayısı.');
        }
      }

      // Geçersiz ölçek kontrolü
      if (!scales[i].isFinite || scales[i] <= 0) {
        throw StateError('Geçersiz standardizasyon ölçeği.');
      }

      // Standardizasyon işlemi
      final standardizedValue = (value - means[i]) / scales[i];

      standardizedValues.add(standardizedValue);
    }

    // Polinom özelliklerinin oluşturulması
    final List<double> transformedFeatures = [];

    for (final powerRow in powers) {
      double featureValue = 1.0;

      for (int i = 0; i < features.length; i++) {
        final exponent = powerRow[i];

        if (exponent < 0) {
          throw StateError('Geçersiz polinom üssü.');
        }

        for (int j = 0; j < exponent; j++) {
          featureValue *= standardizedValues[i];
        }
      }

      transformedFeatures.add(featureValue);
    }

    // Regresyon tahmininin hesaplanması
    double prediction = intercept;

    for (int i = 0; i < coefficients.length; i++) {
      prediction += coefficients[i] * transformedFeatures[i];
    }

    // Sonlu sayı kontrolü
    if (!prediction.isFinite) {
      throw StateError('Model geçerli bir sayı üretemedi.');
    }

    return prediction;
  }
}
