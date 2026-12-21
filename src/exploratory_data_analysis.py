import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Temizlenmiş veri setinin konumu
DATA_PATH = BASE_DIR / "data" / "cleaned_auto_mpg.csv"

# Grafiklerin kaydedileceği klasör
REPORTS_DIR = BASE_DIR / "reports"

# Rapor klasörünün kontrol edilmesi
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FUELPREDICT - KESIFSEL VERI ANALIZI")
print("=" * 60)

# Temizlenmiş veri setinin okunması
df = pd.read_csv(DATA_PATH)

print("\nVeri seti basariyla okundu.")
print("Veri setinin boyutu:", df.shape)

print("\nIlk 5 satir:")
print(df.head().round(2))

# Grafik temasının belirlenmesi
sns.set_theme(style="whitegrid")

# Grafik çözünürlüğü
plt.rcParams["figure.dpi"] = 100

# Yakıt tüketimi dağılımı
plt.figure(figsize=(10, 6))

sns.histplot(
    data=df,
    x="fuel_consumption",
    bins=20,
    kde=True,
    color="royalblue"
)

plt.title("Araçların Yakıt Tüketimi Dağılımı")
plt.xlabel("Yakıt Tüketimi (L/100 km)")
plt.ylabel("Araç Sayısı")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "fuel_consumption_distribution.png",
    dpi=300
)

plt.close()

print("\nGrafik 1 kaydedildi: Yakit tuketimi dagilimi")

# Araç ağırlığı ve yakıt tüketimi
plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=df,
    x="weight_kg",
    y="fuel_consumption",
    color="royalblue",
    alpha=0.7
)

plt.title("Araç Ağırlığı ve Yakıt Tüketimi İlişkisi")
plt.xlabel("Araç Ağırlığı (kg)")
plt.ylabel("Yakıt Tüketimi (L/100 km)")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "weight_vs_fuel_consumption.png",
    dpi=300
)

plt.close()

print("Grafik 2 kaydedildi: Agirlik ve yakit tuketimi")

# Motor hacmi ve yakıt tüketimi
plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=df,
    x="engine_size_cc",
    y="fuel_consumption",
    color="darkorange",
    alpha=0.7
)

plt.title("Motor Hacmi ve Yakıt Tüketimi İlişkisi")
plt.xlabel("Motor Hacmi (cc)")
plt.ylabel("Yakıt Tüketimi (L/100 km)")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "engine_size_vs_fuel_consumption.png",
    dpi=300
)

plt.close()

print("Grafik 3 kaydedildi: Motor hacmi ve yakit tuketimi")

# Motor gücü ve yakıt tüketimi
plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=df,
    x="horsepower",
    y="fuel_consumption",
    color="seagreen",
    alpha=0.7
)

plt.title("Motor Gücü ve Yakıt Tüketimi İlişkisi")
plt.xlabel("Motor Gücü (HP)")
plt.ylabel("Yakıt Tüketimi (L/100 km)")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "horsepower_vs_fuel_consumption.png",
    dpi=300
)

plt.close()

print("Grafik 4 kaydedildi: Motor gucu ve yakit tuketimi")

# Silindir sayısına göre yakıt tüketimi
plt.figure(figsize=(10, 6))

sns.boxplot(
    data=df,
    x="cylinders",
    y="fuel_consumption",
    color="skyblue"
)

plt.title("Silindir Sayısına Göre Yakıt Tüketimi")
plt.xlabel("Silindir Sayısı")
plt.ylabel("Yakıt Tüketimi (L/100 km)")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "cylinders_vs_fuel_consumption.png",
    dpi=300
)

plt.close()

print("Grafik 5 kaydedildi: Silindir sayisi ve yakit tuketimi")

# Korelasyon matrisinin hesaplanması
correlation_matrix = df.corr(method="pearson")

print("\nKORELASYON MATRISI:")
print(correlation_matrix.round(3))

# Korelasyon grafiği
plt.figure(figsize=(10, 7))

sns.heatmap(
    correlation_matrix,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    center=0,
    linewidths=0.5
)

plt.title("Değişkenler Arasındaki Korelasyon Matrisi")

plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "correlation_heatmap.png",
    dpi=300
)

plt.close()

print("Grafik 6 kaydedildi: Korelasyon matrisi")

# Hedef değişken ile korelasyonların hesaplanması
target_correlations = correlation_matrix[
    "fuel_consumption"
].drop("fuel_consumption")

# İlişki gücüne göre sıralama
sorted_correlations = target_correlations.sort_values(
    key=lambda values: values.abs(),
    ascending=False
)

print("\nYAKIT TUKETIMI ILE KORELASYONLAR:")
print(sorted_correlations.round(4))

# En güçlü doğrusal ilişkiye sahip değişken
strongest_feature = sorted_correlations.index[0]

print("\nEn guclu dogrusal iliskiye sahip degisken:")
print(strongest_feature)

print(
    "Korelasyon degeri:",
    round(sorted_correlations.iloc[0], 4)
)

# Silindir sayısına göre istatistiksel analiz
cylinder_analysis = df.groupby("cylinders")[
    "fuel_consumption"
].agg(
    ["count", "mean", "median", "min", "max"]
)

print("\nSILINDIR SAYISINA GORE YAKIT TUKETIMI:")
print(cylinder_analysis.round(2))

# Korelasyon matrisinin kaydedilmesi
correlation_matrix.to_csv(
    REPORTS_DIR / "correlation_matrix.csv"
)

# Hedef değişken korelasyonlarının kaydedilmesi
sorted_correlations.to_csv(
    REPORTS_DIR / "target_correlations.csv",
    header=["correlation"]
)

# Silindir analizinin kaydedilmesi
cylinder_analysis.to_csv(
    REPORTS_DIR / "cylinder_analysis.csv"
)

print("\nAnaliz sonuclari CSV olarak kaydedildi.")

print("\n" + "=" * 60)
print("KESIFSEL VERI ANALIZI TAMAMLANDI!")
print("=" * 60)

print("\nGrafiklerin ve raporlarin konumu:")
print(REPORTS_DIR)

