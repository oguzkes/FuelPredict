import pandas as pd
from pathlib import Path

# Ana proje klasörünün belirlenmesi
BASE_DIR = Path(__file__).resolve().parent.parent

# Veri setinin dosya yolu
DATA_PATH = BASE_DIR / "data" / "auto-mpg.data"

print("=" * 60)
print("FUELPREDICT - VERI SETI ANALIZI")
print("=" * 60)

print("\nVeri setinin dosya yolu:")
print(DATA_PATH)

# Veri setinin sütun isimleri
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

print("\nVeri seti basariyla okundu!")

# İlk 5 satır
print("\nVERI SETININ ILK 5 SATIRI:")
print(df.head())

# Son 5 satır
print("\nVERI SETININ SON 5 SATIRI:")
print(df.tail())

# Veri setinin boyutu
print("\nVERI SETININ BOYUTU:")
print(df.shape)

print("Toplam satir sayisi:", df.shape[0])
print("Toplam sutun sayisi:", df.shape[1])

# Sütun isimleri
print("\nSUTUN ISIMLERI:")
print(df.columns.tolist())

# Veri setinin genel bilgileri
print("\nVERI SETININ GENEL BILGILERI:")
df.info()

# Sütunların veri tipleri
print("\nVERI TIPLERI:")
print(df.dtypes)

# Sütunlardaki eksik değerlerin sayısı
print("\nEKSIK VERI SAYILARI:")
print(df.isnull().sum())

# Toplam eksik veri sayısı
print("\nToplam eksik veri sayisi:")
print(df.isnull().sum().sum())

# Eksik veri içeren satırlar
print("\nEKSIK VERI ICEREN SATIRLAR:")
print(df[df.isnull().any(axis=1)])

# Tekrarlanan satırların sayısı
print("\nTEKRARLANAN VERI SAYISI:")
print(df.duplicated().sum())

# Sayısal sütunların istatistiksel analizi
print("\nISTATISTIKSEL ANALIZ:")
print(df.describe().round(2))

# Hedef değişkenin incelenmesi
print("\nYAKIT EKONOMISI ANALIZI:")

print("En dusuk MPG:", df["mpg"].min())
print("En yuksek MPG:", df["mpg"].max())
print("Ortalama MPG:", round(df["mpg"].mean(), 2))
print("Medyan MPG:", df["mpg"].median())

print("\n" + "=" * 60)
print("VERI SETI ANALIZI TAMAMLANDI!")
print("=" * 60)

