import 'package:material_ui/material_ui.dart';

import '../theme/app_theme.dart';
import '../services/analysis_service.dart';

class AnalysisScreen extends StatefulWidget {
  final Map<String, dynamic> model;

  const AnalysisScreen({super.key, required this.model});

  @override
  State<AnalysisScreen> createState() => _AnalysisScreenState();
}

class _AnalysisScreenState extends State<AnalysisScreen> {
  // Analiz bilgilerinin yüklenmesi
  late final Future<Map<String, dynamic>> _comparisonFuture;

  @override
  void initState() {
    super.initState();

    _comparisonFuture = AnalysisService.loadComparison();
  }

  // Sayısal değerlerin biçimlendirilmesi
  String _formatMetric(dynamic value) {
    return (value as num).toStringAsFixed(4);
  }

  // Bölüm başlığı
  Widget _sectionTitle(String title, IconData icon) {
    return Row(
      children: [
        Icon(icon, color: AppTheme.accent, size: 26),

        const SizedBox(width: 10),

        Expanded(
          child: Text(
            title,
            style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
          ),
        ),
      ],
    );
  }

  // Performans metrik kartı
  Widget _metricCard(String title, String value, String unit, IconData icon) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),

        child: Column(
          children: [
            Icon(icon, color: AppTheme.accent, size: 28),

            const SizedBox(height: 12),

            Text(
              title,

              textAlign: TextAlign.center,

              style: const TextStyle(color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 8),

            FittedBox(
              fit: BoxFit.scaleDown,

              child: Text(
                value,

                style: const TextStyle(
                  fontSize: 26,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),

            const SizedBox(height: 6),

            Text(
              unit,

              textAlign: TextAlign.center,

              style: const TextStyle(
                fontSize: 11,
                color: AppTheme.secondaryText,
              ),
            ),
          ],
        ),
      ),
    );
  }

  // Seçilen model kartı
  Widget _buildSelectedModelCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),

        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,

          children: [
            const Row(
              children: [
                Icon(Icons.emoji_events, size: 30, color: AppTheme.accent),

                SizedBox(width: 12),

                Expanded(
                  child: Text(
                    'En Başarılı Model',

                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 16),

            Text(
              '${widget.model['model_name']}',

              style: const TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.bold,
                color: AppTheme.accent,
              ),
            ),

            const SizedBox(height: 10),

            const Text(
              'Model, en düşük ortalama çapraz '
              'doğrulama RMSE değerine göre '
              'seçilmiştir.',

              style: TextStyle(color: AppTheme.secondaryText),
            ),
          ],
        ),
      ),
    );
  }

  // Eğitim ve test kayıtları
  Widget _buildDatasetCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),

        child: Column(
          children: [
            ListTile(
              leading: const Icon(Icons.storage, color: AppTheme.accent),

              title: const Text('Eğitim Verisi'),

              trailing: Text('${widget.model['training_samples']} araç'),
            ),

            const Divider(),

            ListTile(
              leading: const Icon(Icons.fact_check, color: AppTheme.accent),

              title: const Text('Bağımsız Test Verisi'),

              trailing: Text('${widget.model['test_samples']} araç'),
            ),

            const Divider(),

            ListTile(
              leading: const Icon(Icons.dataset, color: AppTheme.accent),

              title: const Text('Veri Seti'),

              subtitle: Text('${widget.model['dataset']}'),
            ),
          ],
        ),
      ),
    );
  }

  // Bağımsız test metrikleri
  Widget _buildTestMetrics() {
    final metrics = Map<String, dynamic>.from(widget.model['test_performance']);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,

      children: [
        _sectionTitle('Bağımsız Test Sonuçları', Icons.analytics),

        const SizedBox(height: 8),

        const Text(
          'Yalnızca seçilen modelin bağımsız '
          'test performansı.',

          style: TextStyle(color: AppTheme.secondaryText),
        ),

        const SizedBox(height: 12),

        Row(
          children: [
            Expanded(
              child: _metricCard(
                'Test MAE',
                _formatMetric(metrics['mae']),
                'L/100 km',
                Icons.analytics,
              ),
            ),

            Expanded(
              child: _metricCard(
                'Test MSE',
                _formatMetric(metrics['mse']),
                '(L/100 km)²',
                Icons.functions,
              ),
            ),
          ],
        ),

        Row(
          children: [
            Expanded(
              child: _metricCard(
                'Test RMSE',
                _formatMetric(metrics['rmse']),
                'L/100 km',
                Icons.show_chart,
              ),
            ),

            Expanded(
              child: _metricCard(
                'Test R²',
                _formatMetric(metrics['r2']),
                'Belirleme katsayısı',
                Icons.insights,
              ),
            ),
          ],
        ),
      ],
    );
  }

  // Model karşılaştırma tablosu
  Widget _buildComparisonTable(Map<String, dynamic> comparison) {
    final models = (comparison['models'] as List)
        .map((item) => Map<String, dynamic>.from(item))
        .toList();

    final selectedModel = comparison['selected_model'];

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),

        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,

          children: [
            const Text(
              'Çapraz Doğrulama Sonuçları',

              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),

            const SizedBox(height: 8),

            const Text(
              '5 katlı çapraz doğrulama ortalamaları. '
              'Tablo RMSE değerine göre sıralanmıştır.',

              style: TextStyle(color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 16),

            const Row(
              children: [
                Icon(Icons.swipe_left, color: AppTheme.accent),

                SizedBox(width: 8),

                Expanded(
                  child: Text(
                    'Diğer metrikler için tabloyu '
                    'yana kaydırınız.',

                    style: TextStyle(
                      color: AppTheme.secondaryText,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 10),

            // Yatay kaydırılabilir tablo
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,

              child: DataTable(
                columnSpacing: 24,

                columns: const [
                  DataColumn(label: Text('Model')),

                  DataColumn(label: Text('Özellik'), numeric: true),

                  DataColumn(label: Text('MAE'), numeric: true),

                  DataColumn(label: Text('MSE'), numeric: true),

                  DataColumn(label: Text('RMSE'), numeric: true),

                  DataColumn(label: Text('R²'), numeric: true),

                  DataColumn(label: Text('RMSE Std.'), numeric: true),
                ],

                rows: models.map((row) {
                  final isBest = row['model'] == selectedModel;

                  return DataRow(
                    cells: [
                      DataCell(
                        Row(
                          children: [
                            if (isBest) ...[
                              const Icon(
                                Icons.emoji_events,

                                color: AppTheme.accent,

                                size: 18,
                              ),

                              const SizedBox(width: 8),
                            ],

                            Text(
                              '${row['model']}',

                              style: TextStyle(
                                fontWeight: isBest
                                    ? FontWeight.bold
                                    : FontWeight.normal,

                                color: isBest ? AppTheme.accent : null,
                              ),
                            ),
                          ],
                        ),
                      ),

                      DataCell(Text('${row['feature_count']}')),

                      DataCell(Text(_formatMetric(row['mae']))),

                      DataCell(Text(_formatMetric(row['mse']))),

                      DataCell(Text(_formatMetric(row['rmse']))),

                      DataCell(Text(_formatMetric(row['r2']))),

                      DataCell(Text(_formatMetric(row['rmse_std']))),
                    ],
                  );
                }).toList(),
              ),
            ),

            const SizedBox(height: 12),

            const Text(
              'MAE ve RMSE için düşük, R² için '
              'yüksek değer tercih edilir. '
              'RMSE Std. katlar arasındaki '
              'RMSE değişkenliğini gösterir.',

              style: TextStyle(fontSize: 12, color: AppTheme.secondaryText),
            ),
          ],
        ),
      ),
    );
  }

  // Grafiğin büyütülerek gösterilmesi
  void _showFullGraph(String title, String assetPath) {
    showDialog<void>(
      context: context,

      builder: (dialogContext) {
        return Dialog(
          insetPadding: const EdgeInsets.all(12),

          child: SizedBox(
            height: 420,

            child: Column(
              children: [
                ListTile(
                  title: Text(title),

                  trailing: IconButton(
                    onPressed: () {
                      Navigator.of(dialogContext).pop();
                    },

                    icon: const Icon(Icons.close),
                  ),
                ),

                Expanded(
                  child: InteractiveViewer(
                    minScale: 1.0,
                    maxScale: 4.0,

                    child: Center(
                      child: Image.asset(assetPath, fit: BoxFit.contain),
                    ),
                  ),
                ),

                const Padding(
                  padding: EdgeInsets.all(12),

                  child: Text(
                    'Grafiği iki parmakla '
                    'yakınlaştırabilirsiniz.',

                    textAlign: TextAlign.center,

                    style: TextStyle(color: AppTheme.secondaryText),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  // Tekrar kullanılabilir grafik kartı
  Widget _graphCard(String title, String assetPath, String description) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),

        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,

          children: [
            Text(
              title,

              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),

            const SizedBox(height: 14),

            ClipRRect(
              borderRadius: BorderRadius.circular(10),

              child: Image.asset(
                assetPath,

                fit: BoxFit.contain,

                errorBuilder: (context, error, stackTrace) {
                  return const Padding(
                    padding: EdgeInsets.all(24),

                    child: Center(child: Text('Grafik yüklenemedi.')),
                  );
                },
              ),
            ),

            const SizedBox(height: 12),

            Text(
              description,

              style: const TextStyle(color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 12),

            OutlinedButton.icon(
              onPressed: () {
                _showFullGraph(title, assetPath);
              },

              icon: const Icon(Icons.zoom_in),

              label: const Text('Grafiği Büyüt'),
            ),
          ],
        ),
      ),
    );
  }

  // Performans metriklerinin açıklanması
  Widget _buildMetricExplanations() {
    return const Card(
      child: Padding(
        padding: EdgeInsets.all(12),

        child: Column(
          children: [
            ExpansionTile(
              leading: Icon(Icons.info_outline),

              title: Text('MAE Nedir?'),

              children: [
                Padding(
                  padding: EdgeInsets.all(16),

                  child: Text(
                    'Ortalama Mutlak Hata, gerçek '
                    'değerlerle tahminler arasındaki '
                    'mutlak farkların ortalamasıdır. '
                    'Düşük olması tercih edilir.',
                  ),
                ),
              ],
            ),

            ExpansionTile(
              leading: Icon(Icons.info_outline),

              title: Text('MSE Nedir?'),

              children: [
                Padding(
                  padding: EdgeInsets.all(16),

                  child: Text(
                    'Ortalama Kare Hata, tahmin '
                    'hatalarının karelerinin '
                    'ortalamasıdır. Büyük hatalara '
                    'daha fazla ağırlık verir.',
                  ),
                ),
              ],
            ),

            ExpansionTile(
              leading: Icon(Icons.info_outline),

              title: Text('RMSE Nedir?'),

              children: [
                Padding(
                  padding: EdgeInsets.all(16),

                  child: Text(
                    'Ortalama Kare Hatanın kareköküdür. '
                    'Yakıt tüketimiyle aynı ölçü '
                    'birimine sahiptir. Model '
                    'karşılaştırmamızın temel '
                    'seçim kriteridir.',
                  ),
                ),
              ],
            ),

            ExpansionTile(
              leading: Icon(Icons.info_outline),

              title: Text('R² Nedir?'),

              children: [
                Padding(
                  padding: EdgeInsets.all(16),

                  child: Text(
                    'Belirleme katsayısı, modelin '
                    'hedef değişkendeki değişkenliği '
                    'ne ölçüde açıklayabildiğini '
                    'değerlendirir. En yüksek değeri '
                    '1 olup negatif de olabilir. '
                    'Bir doğruluk yüzdesi değildir.',
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  // Ana analiz ekranı
  @override
  Widget build(BuildContext context) {
    return FutureBuilder<Map<String, dynamic>>(
      future: _comparisonFuture,

      builder: (context, snapshot) {
        // Analiz dosyası yüklenirken
        if (snapshot.connectionState != ConnectionState.done) {
          return const Center(child: CircularProgressIndicator());
        }

        // Analiz yükleme hatası
        if (snapshot.hasError || !snapshot.hasData) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(24),

              child: Text(
                'Analiz dosyaları yüklenemedi.',

                textAlign: TextAlign.center,
              ),
            ),
          );
        }

        final comparison = snapshot.data!;

        // Analiz ve tahmin modelinin uyumluluğu
        if (comparison['selected_model'] != widget.model['model_name']) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(24),

              child: Text(
                'Analiz sonuçları mevcut tahmin '
                'modeliyle uyuşmuyor.',

                textAlign: TextAlign.center,
              ),
            ),
          );
        }

        return ListView(
          padding: const EdgeInsets.all(16),

          children: [
            const Text(
              'Model Performans Analizi',

              style: TextStyle(fontSize: 26, fontWeight: FontWeight.bold),
            ),

            const SizedBox(height: 8),

            const Text(
              'Regresyon modellerinin bilimsel '
              'performans değerlendirmesi.',

              style: TextStyle(color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 20),

            _buildSelectedModelCard(),

            const SizedBox(height: 16),

            _buildDatasetCard(),

            const SizedBox(height: 24),

            _buildTestMetrics(),

            const SizedBox(height: 24),

            _sectionTitle('Model Karşılaştırması', Icons.compare_arrows),

            const SizedBox(height: 12),

            _buildComparisonTable(comparison),

            const SizedBox(height: 24),

            _sectionTitle('Performans Grafikleri', Icons.bar_chart),

            const SizedBox(height: 12),

            _graphCard(
              'RMSE Karşılaştırması',

              AnalysisService.rmseGraph,

              'Üç modelin 5 katlı çapraz doğrulama '
                  'RMSE değerleri karşılaştırılmıştır. '
                  'Düşük RMSE daha iyidir.',
            ),

            const SizedBox(height: 12),

            _graphCard(
              'R² Karşılaştırması',

              AnalysisService.r2Graph,

              'Modellerin ortalama çapraz doğrulama '
                  'R² değerleri karşılaştırılmıştır.',
            ),

            const SizedBox(height: 12),

            _graphCard(
              'Gerçek ve Tahmini Değerler',

              AnalysisService.predictionGraph,

              'Seçilen modelin bağımsız test '
                  'verilerindeki gerçek ve tahmini '
                  'yakıt tüketimi değerleri.',
            ),

            const SizedBox(height: 24),

            _sectionTitle('Performans Metrikleri', Icons.menu_book),

            const SizedBox(height: 12),

            _buildMetricExplanations(),

            const SizedBox(height: 24),

            const Text(
              'FuelPredict • UCI Auto MPG\n'
              '1970–1982 model araç verileri\n'
              'Akademik makine öğrenmesi projesi',

              textAlign: TextAlign.center,

              style: TextStyle(fontSize: 12, color: AppTheme.secondaryText),
            ),

            const SizedBox(height: 20),
          ],
        );
      },
    );
  }
}
