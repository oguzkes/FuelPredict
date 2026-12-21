import pandas as pd
import numpy as np
from pathlib import Path

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Ham veri setinin dosya yolu
DATA_PATH = BASE_DIR / "data" / "auto-mpg.data"

# Temizlenmiş veri setinin kaydedileceği konum
OUTPUT_PATH = BASE_DIR / "data" / "cleaned_auto_mpg.csv"

print("=" * 60)
print("FUELPREDICT - VERI ON ISLEME")
print("=" * 60)

# Sütun isimleri
column_names = [
    "mpg",
    "cylinders",
    "displacement",
    "horsepower",
    "weight",
    "acceleration",
    "model_year",
    "origin",
    "car_name"
]

# Veri setinin okunması
df = pd.read_csv(
    DATA_PATH,
    sep=r"\s+",
    header=None,
    names=column_names,
    na_values="?",
    quotechar='"'
)

# Başlangıçtaki kayıt sayısı
initial_rows = len(df)

print("\nVeri seti basariyla okundu.")
print("Baslangic boyutu:", df.shape)

# Eksik verilerin kontrol edilmesi
print("\nEKSIK VERI TEMIZLEME")
print("-" * 40)

print("Temizleme oncesi eksik veriler:")
print(df.isnull().sum())

# Eksik değer içeren satırların silinmesi
before_missing = len(df)

df = df.dropna().copy()

after_missing = len(df)

print("\nSilinen satir sayisi:", before_missing - after_missing)
print("Kalan satir sayisi:", after_missing)

print("\nKalan eksik veri sayisi:")
print(df.isnull().sum().sum())

# Tekrarlanan verilerin kontrol edilmesi
print("\nTEKRARLANAN VERI TEMIZLEME")
print("-" * 40)

duplicate_count = df.duplicated().sum()

print("Tekrarlanan satir sayisi:", duplicate_count)

# Tamamen aynı satırların kaldırılması
df = df.drop_duplicates().copy()

# Satır indekslerinin yeniden düzenlenmesi
df = df.reset_index(drop=True)

print("Guncel veri seti boyutu:", df.shape)

# Kullanılmayacak sütunların belirlenmesi
columns_to_drop = [
    "acceleration",
    "model_year",
    "origin",
    "car_name"
]

# Gereksiz sütunların kaldırılması
df = df.drop(columns=columns_to_drop)

print("\nGEREKSIZ SUTUNLAR KALDIRILDI")
print("-" * 40)

print("Kalan sutunlar:")
print(df.columns.tolist())

print("Guncel boyut:", df.shape)

# Yakıt ekonomisinin geçerlilik kontrolü
if (df["mpg"] <= 0).any():
    raise ValueError("MPG degeri sifirdan buyuk olmalidir.")

# MPG -> L/100 km
df["fuel_consumption"] = 235.214583 / df["mpg"]

# Cubic inch -> cc
df["engine_size_cc"] = df["displacement"] * 16.387064

# Pound -> kilogram
df["weight_kg"] = df["weight"] * 0.45359237

print("\nBIRIM DONUSUMLERI TAMAMLANDI")
print("-" * 40)

print(df.head())

# Eski ölçü birimlerinin kaldırılması
df = df.drop(
    columns=[
        "mpg",
        "displacement",
        "weight"
    ]
)

# Sütunların yeniden sıralanması
df = df[
    [
        "engine_size_cc",
        "horsepower",
        "weight_kg",
        "cylinders",
        "fuel_consumption"
    ]
]

print("\nYENI VERI SETI:")
print(df.head().round(2))

# Veri doğrulama
print("\nVERI DOGRULAMA")
print("-" * 40)

# Eksik değer kontrolü
if df.isnull().any().any():
    raise ValueError("Veri setinde eksik deger bulunuyor.")

# Sayısal ve sonlu değer kontrolü
if not np.isfinite(df.to_numpy(dtype=float)).all():
    raise ValueError("Gecersiz sayisal deger bulunuyor.")

# Sıfır veya negatif değer kontrolü
if (df <= 0).any().any():
    raise ValueError("Sifir veya negatif deger bulunuyor.")

print("Eksik veri sayisi:", df.isnull().sum().sum())

print("Gecersiz sayisal veri: Yok")
print("Sifir veya negatif veri: Yok")
print("Veri dogrulama basarili.")

# Temizlenmiş veri setinin kaydedilmesi
df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8"
)

print("\nVERI SETI KAYDEDILDI")
print("-" * 40)

print("Dosya konumu:")
print(OUTPUT_PATH)

# Veri ön işleme sonuçları
final_rows = len(df)
removed_rows = initial_rows - final_rows

print("\n" + "=" * 60)
print("VERI ON ISLEME SONUCLARI")
print("=" * 60)

print("Baslangic satir sayisi:", initial_rows)
print("Son satir sayisi:", final_rows)
print("Toplam silinen satir:", removed_rows)
print("Son sutun sayisi:", df.shape[1])
print("Eksik veri sayisi:", df.isnull().sum().sum())

print("\nSON ISTATISTIKSEL ANALIZ:")
print(df.describe().round(2))

print("\n" + "=" * 60)
print("VERI ON ISLEME BASARIYLA TAMAMLANDI!")
print("=" * 60)