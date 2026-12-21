import 'dart:convert';

import 'package:flutter/services.dart';

class AnalysisService {
  // Analiz JSON dosyasının adresi
  static const String comparisonPath = 'assets/analysis/model_comparison.json';

  // Grafik dosyalarının adresleri
  static const String rmseGraph = 'assets/analysis/rmse_comparison.png';

  static const String r2Graph = 'assets/analysis/r2_comparison.png';

  static const String predictionGraph =
      'assets/analysis/best_model_test_predictions.png';

  // Model karşılaştırma sonuçlarının okunması
  static Future<Map<String, dynamic>> loadComparison() async {
    final content = await rootBundle.loadString(comparisonPath);

    final data = jsonDecode(content) as Map<String, dynamic>;

    // JSON sürümünün kontrol edilmesi
    if (data['schema_version'] != 1) {
      throw const FormatException('Desteklenmeyen analiz dosyası.');
    }

    // Model seçim yönteminin kontrol edilmesi
    if (data['selection_metric'] != 'cv_rmse') {
      throw const FormatException('Model seçim yöntemi uyumsuz.');
    }

    // Model kayıtlarının kontrol edilmesi
    final models = data['models'];

    if (models is! List || models.length != 3) {
      throw const FormatException('Model karşılaştırma kayıtları eksik.');
    }

    return data;
  }
}
