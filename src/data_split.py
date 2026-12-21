import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Veri klasörü
DATA_DIR = BASE_DIR / "data"

# Temizlenmiş veri setinin konumu
DATA_PATH = DATA_DIR / "cleaned_auto_mpg.csv"

print("=" * 60)
print("FUELPREDICT - EGITIM VE TEST VERILERI")
print("=" * 60)

# Temizlenmiş veri setinin okunması
df = pd.read_csv(DATA_PATH)

print("\nVeri seti basariyla okundu.")
print("Veri setinin boyutu:", df.shape)

print("\nIlk 5 satir:")
print(df.head().round(2))

print("\nSutun isimleri:")
print(df.columns.tolist())

# Bağımsız değişkenlerin belirlenmesi
feature_columns = [
    "engine_size_cc",
    "horsepower",
    "weight_kg",
    "cylinders"
]

# Bağımsız değişkenler
X = df[feature_columns]

# Bağımlı değişken
y = df["fuel_consumption"]

print("\nBAGIMSIZ DEGISKENLER (X):")
print(X.head().round(2))

print("\nBAGIMLI DEGISKEN (y):")
print(y.head().round(2))

print("\nX boyutu:", X.shape)
print("y boyutu:", y.shape)

# Eğitim ve test verilerinin ayrılması
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    shuffle=True
)

print("\nEGITIM VE TEST VERILERI AYRILDI.")

# Eğitim ve test veri boyutları
print("\nVERI BOYUTLARI")
print("-" * 40)

print("X_train boyutu:", X_train.shape)
print("X_test boyutu:", X_test.shape)
print("y_train boyutu:", y_train.shape)
print("y_test boyutu:", y_test.shape)

# Kayıt sayıları
print("\nEGITIM VE TEST KAYIT SAYILARI")
print("-" * 40)

print("Toplam veri sayisi:", len(df))
print("Egitim veri sayisi:", len(X_train))
print("Test veri sayisi:", len(X_test))

# Gerçekleşen yüzdelik oranlar
train_ratio = len(X_train) / len(df) * 100
test_ratio = len(X_test) / len(df) * 100

print("Egitim orani: %", round(train_ratio, 2))
print("Test orani: %", round(test_ratio, 2))

# Eğitim ve test verilerinin doğrulanması
print("\nVERI DOGRULAMA")
print("-" * 40)

# Toplam kayıt sayısı kontrolü
if len(X_train) + len(X_test) != len(df):
    raise ValueError("Toplam veri sayisi hatali.")

# Eğitim giriş ve hedef verilerinin kontrolü
if not X_train.index.equals(y_train.index):
    raise ValueError("Egitim verileri eslesmiyor.")

# Test giriş ve hedef verilerinin kontrolü
if not X_test.index.equals(y_test.index):
    raise ValueError("Test verileri eslesmiyor.")

# Eğitim ve test kayıtlarının kesişim kontrolü
common_indices = set(X_train.index).intersection(
    X_test.index
)

if common_indices:
    raise ValueError("Egitim ve test kayitlari kesisiyor.")

print("Toplam veri sayisi: Dogru")
print("X ve y eslesmeleri: Dogru")
print("Ortak satir indeksi sayisi:", len(common_indices))
print("Veri dogrulama basarili.")

# Eğitim verilerinin kaydedilmesi
X_train.to_csv(
    DATA_DIR / "X_train.csv",
    index=False
)

y_train.to_csv(
    DATA_DIR / "y_train.csv",
    index=False
)

# Test verilerinin kaydedilmesi
X_test.to_csv(
    DATA_DIR / "X_test.csv",
    index=False
)

y_test.to_csv(
    DATA_DIR / "y_test.csv",
    index=False
)

print("\nEGITIM VE TEST VERILERI KAYDEDILDI.")

print("X_train.csv")
print("X_test.csv")
print("y_train.csv")
print("y_test.csv")

# İşlem sonuçlarının gösterilmesi
print("\n" + "=" * 60)
print("VERI AYIRMA SONUCLARI")
print("=" * 60)

print("Toplam arac sayisi:", len(df))
print("Egitim arac sayisi:", len(X_train))
print("Test arac sayisi:", len(X_test))

print("Bagimsiz degisken sayisi:", X.shape[1])
print("Bagimli degisken: fuel_consumption")

print("Ortak satir sayisi:", len(common_indices))

print("\nDosyalarin kaydedildigi klasor:")
print(DATA_DIR)

print("\n" + "=" * 60)
print("EGITIM VE TEST VERILERI BASARIYLA AYRILDI!")
print("=" * 60)

