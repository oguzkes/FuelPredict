import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from pathlib import Path

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Veri klasörü
DATA_DIR = BASE_DIR / "data"

# Model klasörü
MODELS_DIR = BASE_DIR / "models"

# Rapor klasörü
REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FUELPREDICT - MODEL COMPARISON")
print("=" * 60)

# Simple Linear Regression sonuçları
simple_results = pd.read_csv(
    REPORTS_DIR /
    "simple_linear_regression_metrics.csv"
)

# Multiple Linear Regression sonuçları
multiple_results = pd.read_csv(
    REPORTS_DIR /
    "multiple_linear_regression_metrics.csv"
)

# Polynomial Regression sonuçları
polynomial_results = pd.read_csv(
    REPORTS_DIR /
    "polynomial_regression_metrics.csv"
)

print("\nMODEL PERFORMANS DOSYALARI OKUNDU.")

print("\nSimple Linear Regression:")
print(simple_results.to_string(index=False))

print("\nMultiple Linear Regression:")
print(multiple_results.to_string(index=False))

print("\nPolynomial Regression:")
print(polynomial_results.to_string(index=False))

# Model sonuçlarının birleştirilmesi
comparison = pd.concat(
    [
        simple_results,
        multiple_results,
        polynomial_results
    ],
    ignore_index=True
)

print("\nBIRLESTIRILMIS MODEL SONUCLARI")
print("-" * 60)

print(comparison.round(4).to_string(index=False))

# Modellerin RMSE değerlerine göre sıralanması
comparison = comparison.sort_values(
    by="rmse",
    ascending=True
).reset_index(drop=True)

print("\nMODEL BASARI SIRALAMASI")
print("-" * 60)

print(comparison.round(4).to_string(index=False))

# En başarılı modelin seçilmesi
best_model_name = comparison.iloc[0]["model"]

best_rmse = comparison.iloc[0]["rmse"]

best_r2 = comparison.iloc[0]["r2"]

print("\nEN BASARILI MODEL")
print("-" * 40)

print("Model:", best_model_name)
print("Dogrulama RMSE:", round(best_rmse, 4))
print("Dogrulama R2:", round(best_r2, 4))

# Karşılaştırma tablosunun kaydedilmesi
comparison.to_csv(
    REPORTS_DIR / "model_comparison.csv",
    index=False
)

# RMSE karşılaştırma grafiği
plt.figure(figsize=(10, 6))

# En başarılı modelin farklı renkle gösterilmesi
colors = [
    "seagreen" if name == best_model_name
    else "royalblue"
    for name in comparison["model"]
]

bars = plt.bar(
    comparison["model"],
    comparison["rmse"],
    color=colors
)

# Sütunların üzerine değerlerin yazılması
plt.bar_label(
    bars,
    fmt="%.4f",
    padding=5
)

plt.title("Model Karşılaştırması - RMSE")
plt.xlabel("Makine Öğrenmesi Modelleri")
plt.ylabel("Ortalama CV RMSE (L/100 km)")

plt.xticks(rotation=15)
plt.ylim(0, comparison["rmse"].max() * 1.2)

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "rmse_comparison.png",
    dpi=300
)

plt.close()

print("\nRMSE karsilastirma grafigi kaydedildi.")

# R2 karşılaştırma grafiği
plt.figure(figsize=(10, 6))

bars = plt.bar(
    comparison["model"],
    comparison["r2"],
    color=colors
)

plt.bar_label(
    bars,
    fmt="%.4f",
    padding=5
)

plt.title("Model Karşılaştırması - R²")
plt.xlabel("Makine Öğrenmesi Modelleri")
plt.ylabel("Ortalama CV R² Skoru")

plt.xticks(rotation=15)

# Negatif R2 değerlerinin de gösterilmesi
plt.ylim(
    min(0, comparison["r2"].min() - 0.1),
    1.1
)

plt.axhline(0, color="black", linewidth=0.8)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "r2_comparison.png",
    dpi=300
)

plt.close()

print("R2 karsilastirma grafigi kaydedildi.")

# Model isimleri ve dosya yolları
model_files = {
    "Simple Linear Regression":
        "simple_linear_regression.joblib",

    "Multiple Linear Regression":
        "multiple_linear_regression.joblib",

    "Polynomial Regression":
        "polynomial_regression.joblib"
}

# En başarılı modelin dosya yolu
BEST_MODEL_PATH = (
    MODELS_DIR / model_files[best_model_name]
)

# Eğitilmiş modelin yüklenmesi
best_model = joblib.load(BEST_MODEL_PATH)

print("\nEN BASARILI MODEL YUKLENDI")
print("-" * 40)

print("Model:", best_model_name)
print("Dosya:", BEST_MODEL_PATH)

# Test giriş verilerinin okunması
X_test = pd.read_csv(
    DATA_DIR / "X_test.csv"
)

# Gerçek test tüketimlerinin okunması
y_test = pd.read_csv(
    DATA_DIR / "y_test.csv"
)["fuel_consumption"]

# Seçilen modele uygun giriş sütunları
if best_model_name == "Simple Linear Regression":
    X_test_selected = X_test[["weight_kg"]]

else:
    feature_columns = [
        "engine_size_cc",
        "horsepower",
        "weight_kg",
        "cylinders"
    ]

    X_test_selected = X_test[feature_columns]

print("\nTEST VERILERI OKUNDU")
print("-" * 40)

print("Test kayit sayisi:", len(X_test_selected))

print("X_test boyutu:", X_test_selected.shape)
print("y_test boyutu:", y_test.shape)

print("\nKullanilan ozellikler:")
print(X_test_selected.columns.tolist())

# Bağımsız test tahminleri
y_pred = best_model.predict(X_test_selected)

# Test performans metrikleri
test_mae = mean_absolute_error(y_test, y_pred)

test_mse = mean_squared_error(y_test, y_pred)

test_rmse = np.sqrt(test_mse)

test_r2 = r2_score(y_test, y_pred)

print("\nBAGIMSIZ TEST SONUCLARI")
print("-" * 40)

print("Model:", best_model_name)

print("Test MAE:", round(test_mae, 4))
print("Test MSE:", round(test_mse, 4))
print("Test RMSE:", round(test_rmse, 4))
print("Test R2:", round(test_r2, 4))

# Grafik sınırlarının belirlenmesi
min_value = min(
    y_test.min(),
    y_pred.min()
)

max_value = max(
    y_test.max(),
    y_pred.max()
)

# Grafik oluşturulması
plt.figure(figsize=(8, 8))

# Gerçek ve tahmin edilen değerler
plt.scatter(
    y_test,
    y_pred,
    color="royalblue",
    alpha=0.7,
    label="Bağımsız Test Tahminleri"
)

# İdeal tahmin doğrusu
plt.plot(
    [min_value, max_value],
    [min_value, max_value],
    color="red",
    linestyle="--",
    linewidth=2,
    label="İdeal Tahmin"
)

plt.title(
    f"{best_model_name}\nBağımsız Test Sonuçları"
)

plt.xlabel("Gerçek Yakıt Tüketimi (L/100 km)")
plt.ylabel("Tahmini Yakıt Tüketimi (L/100 km)")

plt.xlim(min_value, max_value)
plt.ylim(min_value, max_value)

plt.gca().set_aspect("equal", adjustable="box")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORTS_DIR /
    "best_model_test_predictions.png",
    dpi=300
)

plt.close()

print("\nBagimsiz test grafigi kaydedildi.")

# Nihai test performans tablosu
test_results = pd.DataFrame({
    "model": [best_model_name],
    "test_samples": [len(y_test)],
    "mae": [test_mae],
    "mse": [test_mse],
    "rmse": [test_rmse],
    "r2": [test_r2]
})

# Test performansının kaydedilmesi
test_results.to_csv(
    REPORTS_DIR / "best_model_test_metrics.csv",
    index=False
)

# Gerçek ve tahmin edilen tüketimler
prediction_results = pd.DataFrame({
    "actual_fuel_consumption": y_test.to_numpy(),
    "predicted_fuel_consumption": y_pred,
    "absolute_error": np.abs(
        y_test.to_numpy() - y_pred
    )
})

# Araç bazlı tahminlerin kaydedilmesi
prediction_results.to_csv(
    REPORTS_DIR / "best_model_test_predictions.csv",
    index=False
)

print("\nTEST SONUCLARI KAYDEDILDI.")

print("\nIlk 5 test tahmini:")
print(prediction_results.head().round(4))

# Genel model karşılaştırma sonuçları
print("\n" + "=" * 60)
print("FUELPREDICT - GENEL MODEL SONUCLARI")
print("=" * 60)

print("Karsilastirilan model sayisi:",
      len(comparison))

print("Secilen model:", best_model_name)

print("\nCAPRAZ DOGRULAMA SONUCLARI")
print("-" * 40)

print("CV RMSE:", round(best_rmse, 4))
print("CV R2:", round(best_r2, 4))

print("\nBAGIMSIZ TEST SONUCLARI")
print("-" * 40)

print("Test MAE:", round(test_mae, 4))
print("Test MSE:", round(test_mse, 4))
print("Test RMSE:", round(test_rmse, 4))
print("Test R2:", round(test_r2, 4))

print("\nRapor klasoru:")
print(REPORTS_DIR)

print("\n" + "=" * 60)
print("MODEL COMPARISON TAMAMLANDI!")
print("=" * 60)

