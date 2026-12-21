import 'package:material_ui/material_ui.dart';

import '../theme/app_theme.dart';
import '../services/prediction_service.dart';

class PredictionScreen extends StatefulWidget {
  final Map<String, dynamic> model;

  const PredictionScreen({super.key, required this.model});

  @override
  State<PredictionScreen> createState() => _PredictionScreenState();
}

class _PredictionScreenState extends State<PredictionScreen> {
  // Form kontrol anahtarı
  final _formKey = GlobalKey<FormState>();

  // Kullanıcı girişleri
  final Map<String, double> _inputs = {};

  // Makine öğrenmesi tahmin servisi
  late final PredictionService _predictionService = PredictionService(
    widget.model,
  );

  // Tahmin sonucu
  double? _prediction;

  // Tahmin hata mesajı
  String? _predictionError;

  // Özelliklerin Türkçe isimleri
  final Map<String, String> _featureLabels = {
    'engine_size_cc': 'Motor Hacmi',
    'horsepower': 'Motor Gücü',
    'weight_kg': 'Araç Ağırlığı',
    'cylinders': 'Silindir Sayısı',
  };

  // Özelliklerin ölçü birimleri
  final Map<String, String> _featureUnits = {
    'engine_size_cc': 'cc',
    'horsepower': 'HP',
    'weight_kg': 'kg',
    'cylinders': 'Adet',
  };

  // Özelliklerin simgeleri
  final Map<String, IconData> _featureIcons = {
    'engine_size_cc': Icons.settings,
    'horsepower': Icons.speed,
    'weight_kg': Icons.scale,
    'cylinders': Icons.tune,
  };

  // Modelin giriş özellikleri
  List<String> get featureColumns {
    return List<String>.from(widget.model['feature_columns']);
  }

  // Eğitim verilerindeki giriş sınırları
  Map<String, dynamic> get inputRanges {
    return Map<String, dynamic>.from(widget.model['input_ranges']);
  }

  // Virgüllü ve noktalı sayıların okunması
  double? _parseNumber(String? value) {
    return double.tryParse((value ?? '').trim().replaceAll(',', '.'));
  }

  // Araç bilgileri değiştiğinde sonucu temizle
  void _clearStatus() {
    if (_prediction != null || _predictionError != null) {
      setState(() {
        _prediction = null;
        _predictionError = null;
      });
    }
  }

  // Sayısal girişlerin kontrol edilmesi
  String? _validateNumber(String? value, Map<String, dynamic> limits) {
    final number = _parseNumber(value);

    if (number == null || !number.isFinite) {
      return 'Geçerli bir sayı giriniz.';
    }

    if (number <= 0) {
      return 'Değer sıfırdan büyük olmalıdır.';
    }

    final minValue = (limits['min'] as num).toDouble();

    final maxValue = (limits['max'] as num).toDouble();

    if (number < minValue || number > maxValue) {
      return 'Eğitim aralığının dışında.';
    }

    return null;
  }

  // Dinamik giriş alanının oluşturulması
  Widget _buildInputField(String feature) {
    final limits = Map<String, dynamic>.from(inputRanges[feature]);

    final label = _featureLabels[feature] ?? feature;

    final unit = _featureUnits[feature] ?? '';

    final icon = _featureIcons[feature] ?? Icons.edit;

    // Silindir sayısı için seçim kutusu
    if (feature == 'cylinders') {
      final allowedValues = List<int>.from(limits['allowed_values']);

      final median = (limits['median'] as num).toDouble();

      // Ortanca değere en yakın silindir sayısı
      final initialValue = allowedValues.reduce(
        (a, b) => (a - median).abs() <= (b - median).abs() ? a : b,
      );

      return DropdownButtonFormField<int>(
        initialValue: initialValue,
        isExpanded: true,

        decoration: InputDecoration(labelText: label, prefixIcon: Icon(icon)),

        items: allowedValues.map((value) {
          return DropdownMenuItem<int>(
            value: value,
            child: Text('$value Silindir'),
          );
        }).toList(),

        onChanged: (_) => _clearStatus(),

        validator: (value) {
          if (value == null || !allowedValues.contains(value)) {
            return 'Geçerli bir silindir sayısı seçiniz.';
          }

          return null;
        },

        onSaved: (value) {
          _inputs[feature] = value!.toDouble();
        },
      );
    }

    // Diğer özellikler için sayısal giriş
    final median = (limits['median'] as num).toDouble();

    return TextFormField(
      initialValue: median.toString(),

      keyboardType: const TextInputType.numberWithOptions(decimal: true),

      decoration: InputDecoration(
        labelText: label,
        prefixIcon: Icon(icon),
        suffixText: unit,

        helperText:
            'Eğitim aralığı: '
            '${limits['min']} – ${limits['max']}',

        helperMaxLines: 2,
      ),

      validator: (value) {
        return _validateNumber(value, limits);
      },

      onChanged: (_) => _clearStatus(),

      onSaved: (value) {
        _inputs[feature] = _parseNumber(value)!;
      },
    );
  }

  // Yakıt tüketimini hesaplama işlemi
  void _calculatePrediction() {
    // Telefon klavyesini kapat
    FocusScope.of(context).unfocus();

    // Form doğrulama
    if (!_formKey.currentState!.validate()) {
      setState(() {
        _prediction = null;
        _predictionError = null;
      });

      return;
    }

    // Kullanıcı girişlerini kaydet
    _inputs.clear();

    _formKey.currentState!.save();

    try {
      // Makine öğrenmesi tahmini
      final result = _predictionService.predict(_inputs);

      // Tahmin sonucunun geçerlilik kontrolü
      if (!result.isFinite || result <= 0) {
        setState(() {
          _prediction = null;

          _predictionError =
              'Model geçerli bir yakıt tüketimi '
              'tahmini üretemedi.';
        });

        return;
      }

      // Tahmin sonucunu ekrana aktar
      setState(() {
        _prediction = result;
        _predictionError = null;
      });
    } catch (error) {
      // Geliştirme sırasında hata kaydı
      debugPrint('Tahmin hatası: $error');

      // Kullanıcıya hata mesajı göster
      setState(() {
        _prediction = null;

        _predictionError = 'Tahmin sırasında bir hata oluştu.';
      });
    }
  }

  // Gerçek tahmin sonuç kartı
  Widget _buildResultCard() {
    // Sonucun olup olmadığını kontrol et
    final hasPrediction = _prediction != null;

    // Sonucun biçimlendirilmesi
    final resultText = hasPrediction ? _prediction!.toStringAsFixed(2) : '--';

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),

        child: Column(
          children: [
            const Text(
              'Tahmini Yakıt Tüketimi',

              textAlign: TextAlign.center,

              style: TextStyle(fontSize: 18, color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 24),

            // Dairesel tahmin göstergesi
            Container(
              width: 170,
              height: 170,

              padding: const EdgeInsets.all(12),

              decoration: BoxDecoration(
                shape: BoxShape.circle,

                border: Border.all(
                  color: hasPrediction
                      ? AppTheme.accent
                      : const Color(0xFF34435B),

                  width: 6,
                ),
              ),

              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,

                children: [
                  const Icon(
                    Icons.local_gas_station,
                    size: 30,
                    color: AppTheme.accent,
                  ),

                  const SizedBox(height: 8),

                  FittedBox(
                    fit: BoxFit.scaleDown,

                    child: Text(
                      resultText,

                      style: const TextStyle(
                        fontSize: 42,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),

                  const Text('L/100 km'),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Tahmin hata mesajı
            if (_predictionError != null)
              Text(
                _predictionError!,

                textAlign: TextAlign.center,

                style: TextStyle(color: Theme.of(context).colorScheme.error),
              )
            // Başarılı tahmin sonucu
            else if (hasPrediction) ...[
              const Row(
                mainAxisAlignment: MainAxisAlignment.center,

                children: [
                  Icon(Icons.check_circle, color: Colors.green, size: 20),

                  SizedBox(width: 8),

                  Flexible(child: Text('Tahmin başarıyla tamamlandı.')),
                ],
              ),

              const SizedBox(height: 12),

              Text(
                'Model, aracın 100 kilometrede '
                'yaklaşık $resultText litre yakıt '
                'tüketeceğini tahmin ediyor.',

                textAlign: TextAlign.center,
              ),

              const SizedBox(height: 12),

              const Text(
                'Bu değer gerçek bir araç ölçümü '
                'değil, makine öğrenmesi tahminidir.',

                textAlign: TextAlign.center,

                style: TextStyle(color: AppTheme.secondaryText, fontSize: 12),
              ),
            ]
            // Henüz tahmin yapılmadığında
            else
              const Text(
                'Tahmin için araç bilgilerini giriniz.',

                textAlign: TextAlign.center,

                style: TextStyle(color: AppTheme.secondaryText),
              ),
          ],
        ),
      ),
    );
  }

  // Ana tahmin ekranı
  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),

      children: [
        // Uygulama başlığı
        Row(
          children: [
            Container(
              padding: const EdgeInsets.all(14),

              decoration: BoxDecoration(
                color: AppTheme.primary,

                borderRadius: BorderRadius.circular(16),
              ),

              child: const Icon(
                Icons.local_gas_station,
                size: 32,
                color: Colors.white,
              ),
            ),

            const SizedBox(width: 14),

            const Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,

                children: [
                  Text(
                    'FuelPredict',

                    style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold),
                  ),

                  Text(
                    'Akıllı yakıt tüketimi tahmini',

                    style: TextStyle(color: AppTheme.secondaryText),
                  ),
                ],
              ),
            ),
          ],
        ),

        const SizedBox(height: 16),

        // Seçilen model bilgisi
        Card(
          child: ListTile(
            leading: const Icon(Icons.psychology, color: AppTheme.accent),

            title: const Text('Kullanılan Model'),

            subtitle: Text('${widget.model['model_name']}'),
          ),
        ),

        const SizedBox(height: 16),

        // Araç bilgileri formu
        Card(
          child: Padding(
            padding: const EdgeInsets.all(20),

            child: Form(
              key: _formKey,

              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,

                children: [
                  const Row(
                    children: [
                      Icon(Icons.directions_car, color: AppTheme.accent),

                      SizedBox(width: 10),

                      Expanded(
                        child: Text(
                          'Araç Bilgileri',

                          style: TextStyle(
                            fontSize: 22,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 20),

                  // Dinamik giriş alanları
                  for (final feature in featureColumns)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 18),

                      child: _buildInputField(feature),
                    ),

                  // Gerçek tahmin butonu
                  ElevatedButton.icon(
                    onPressed: _calculatePrediction,

                    icon: const Icon(Icons.calculate),

                    label: const Text('Yakıt Tüketimini Hesapla'),
                  ),
                ],
              ),
            ),
          ),
        ),

        const SizedBox(height: 16),

        // Tahmin sonucunun gösterilmesi
        _buildResultCard(),

        const SizedBox(height: 16),

        // Veri seti ve proje uyarısı
        const Text(
          'UCI Auto MPG • 1970–1982\n'
          'Akademik tahmin prototipi. '
          'Günümüz araçlarında gerçek tüketim '
          'farklı olabilir.',

          textAlign: TextAlign.center,

          style: TextStyle(color: AppTheme.secondaryText, fontSize: 12),
        ),

        const SizedBox(height: 20),
      ],
    );
  }
}
