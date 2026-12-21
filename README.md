# FuelPredict

## Projenin Amacı

FuelPredict, araçların teknik özelliklerini kullanarak
yakıt tüketimini tahmin eden makine öğrenmesi tabanlı
bir web ve Android uygulamasıdır.

## Kullanılan Veri Seti

- UCI Auto MPG
- Orijinal kayıt sayısı: 398
- Temizlenmiş kayıt sayısı: 392
- Eğitim verisi: 313 araç
- Test verisi: 79 araç
- Araç model yılları: 1970-1982

## Makine Öğrenmesi Modelleri

- Simple Linear Regression
- Multiple Linear Regression
- Polynomial Regression (Degree 2)

En başarılı model, 5 katlı çapraz doğrulama
RMSE değerine göre seçilmiştir.

## Model Performansı

Seçilen model: Polynomial Regression

| Metrik | Sonuç |
|---|---:|
| Test MAE | 1.1690 |
| Test MSE | 2.1690 |
| Test RMSE | 1.4727 |
| Test R² | 0.8470 |

## Kullanılan Teknolojiler

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Joblib
- Streamlit
- Flutter
- Dart

## Web Uygulamasının Çalıştırılması

```bash
cd python_app
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Mobil Uygulamanın Çalıştırılması

```bash
cd mobile_app
flutter pub get
flutter run
```

## Mobil Uygulama Özellikleri

- Çevrimdışı yakıt tüketimi tahmini
- Giriş doğrulama mekanizması
- Model performans analizi
- Regresyon modellerinin karşılaştırılması
- Büyütülebilir performans grafikleri
- 9 başarılı otomatik test
- Ortalama tahmin süresi: 0.010103 ms
- Release APK boyutu: 47.04 MiB

## Projenin Sınırlılıkları

Model, 1970-1982 yıllarına ait araç verileriyle
eğitilmiştir. Günümüz araçlarının gerçek yakıt
tüketimi tahminlerden farklı olabilir.

FuelPredict akademik bir tahmin prototipidir.

## Veri Seti Kaynağı

https://archive.ics.uci.edu/dataset/9/auto-mpg

