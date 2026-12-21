import 'package:material_ui/material_ui.dart';

import '../theme/app_theme.dart';

class AboutScreen extends StatelessWidget {
  final Map<String, dynamic> model;

  const AboutScreen({super.key, required this.model});

  // Bilgi kartı oluşturma
  Widget _infoCard(String title, String description, IconData icon) {
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.all(18),

        leading: Icon(icon, color: AppTheme.accent, size: 30),

        title: Text(title, style: const TextStyle(fontWeight: FontWeight.bold)),

        subtitle: Text(description),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),

      children: [
        const SizedBox(height: 20),

        const Icon(Icons.local_gas_station, size: 80, color: AppTheme.accent),

        const SizedBox(height: 12),

        const Text(
          'FuelPredict',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 32, fontWeight: FontWeight.bold),
        ),

        const Text(
          'Sürüm 1.0.0',
          textAlign: TextAlign.center,
          style: TextStyle(color: AppTheme.secondaryText),
        ),

        const SizedBox(height: 24),

        _infoCard(
          'Projenin Amacı',

          'Araçların teknik özelliklerini kullanarak '
              'makine öğrenmesi yöntemleriyle yakıt '
              'tüketimini tahmin etmek.',

          Icons.flag,
        ),

        _infoCard(
          'Veri Seti',

          '${model['dataset']}\n'
              'Model yılları: '
              '${model['dataset_year_range']}',

          Icons.storage,
        ),

        _infoCard(
          'Makine Öğrenmesi',

          'Simple Linear Regression\n'
              'Multiple Linear Regression\n'
              'Polynomial Regression',

          Icons.psychology,
        ),

        _infoCard(
          'Kullanılan Teknolojiler',

          'Python, Pandas, NumPy, Scikit-learn, '
              'Streamlit, Flutter ve Dart.',

          Icons.code,
        ),

        _infoCard(
          'Projenin Sınırlılıkları',

          'Model, 1970–1982 yıllarına ait araç '
              'verileriyle eğitilmiştir. '
              'Günümüz araçlarının gerçek yakıt '
              'tüketimini kesin olarak belirleyemez.',

          Icons.info_outline,
        ),

        _infoCard(
          'Akademik Bilgiler',

          'Giresun Üniversitesi\n'
              'Bilgisayar Mühendisliği\n'
              'Makine Öğrenmesi Dersi Projesi',

          Icons.school,
        ),

        const SizedBox(height: 20),

        const Text(
          'FuelPredict • 2026',
          textAlign: TextAlign.center,

          style: TextStyle(color: AppTheme.secondaryText),
        ),
      ],
    );
  }
}
