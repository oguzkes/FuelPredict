import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Veri klasörü
DATA_DIR = BASE_DIR / "data"

# Model klasörü
MODELS_DIR = BASE_DIR / "models"

# Rapor klasörü
REPORTS_DIR = BASE_DIR / "reports"

# Klasörlerin kontrol edilmesi
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FUELPREDICT - SIMPLE LINEAR REGRESSION")
print("=" * 60)

# Eğitim verilerinin okunması
X_train = pd.read_csv(DATA_DIR / "X_train.csv")

y_train = pd.read_csv(
    DATA_DIR / "y_train.csv"
)["fuel_consumption"]

print("\nEGITIM VERILERI OKUNDU")

print("X_train boyutu:", X_train.shape)
print("y_train boyutu:", y_train.shape)

# Bağımsız değişkenin seçilmesi
X_train_simple = X_train[["weight_kg"]]

print("\nBASIT DOGRUSAL REGRESYON VERILERI")

print("Bagimsiz degisken: weight_kg")
print("Bagimli degisken: fuel_consumption")

print("\nIlk 5 agirlik degeri:")
print(X_train_simple.head())

print("\nX_train_simple boyutu:")
print(X_train_simple.shape)

# Basit doğrusal regresyon modelinin oluşturulması
model = LinearRegression()

print("\nLINEAR REGRESSION MODELI OLUSTURULDU.")

# Çapraz doğrulama ayarları
cv = KFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Performans metrikleri
scoring = {
    "mae": "neg_mean_absolute_error",
    "mse": "neg_mean_squared_error",
    "rmse": "neg_root_mean_squared_error",
    "r2": "r2"
}

# Çapraz doğrulama işlemi
cv_results = cross_validate(
    model,
    X_train_simple,
    y_train,
    cv=cv,
    scoring=scoring
)

print("\nCAPRAZ DOGRULAMA TAMAMLANDI.")

# Ortalama çapraz doğrulama sonuçları
mae = -cv_results["test_mae"].mean()
mse = -cv_results["test_mse"].mean()
rmse = -cv_results["test_rmse"].mean()
r2 = cv_results["test_r2"].mean()

# RMSE standart sapması
rmse_std = cv_results["test_rmse"].std()

print("\nMODEL PERFORMANS SONUCLARI")
print("-" * 40)

print("Ortalama MAE:", round(mae, 4))
print("Ortalama MSE:", round(mse, 4))
print("Ortalama RMSE:", round(rmse, 4))
print("Ortalama R2:", round(r2, 4))
print("RMSE Standart Sapma:", round(rmse_std, 4))

# Modelin bütün eğitim verileriyle eğitilmesi
model.fit(
    X_train_simple,
    y_train
)

print("\nMODEL BASARIYLA EGITILDI.")

# Regresyon katsayıları
intercept = model.intercept_
coefficient = model.coef_[0]

print("\nREGRESYON KATSAYILARI")
print("-" * 40)

print("Sabit terim (b0):", round(intercept, 6))
print("Egim katsayisi (b1):", round(coefficient, 6))

print("\nREGRESYON DENKLEMI:")

print(
    f"y = {intercept:.6f} + "
    f"({coefficient:.6f} * x)"
)

# Örnek araç ağırlığı
example_weight = 1250

# Modelin beklediği giriş formatı
new_car = pd.DataFrame({
    "weight_kg": [example_weight]
})

# Yakıt tüketimi tahmini
prediction = model.predict(new_car)[0]

print("\nORNEK ARAC TAHMINI")
print("-" * 40)

print("Arac agirligi:", example_weight, "kg")

print(
    "Tahmini yakit tuketimi:",
    round(prediction, 2),
    "L/100 km"
)

# Matematiksel denklemle kontrol
manual_prediction = (
    intercept + coefficient * example_weight
)

print(
    "Matematiksel denklem sonucu:",
    round(manual_prediction, 2),
    "L/100 km"
)

# Grafik için ağırlık değerlerinin oluşturulması
weight_range = np.linspace(
    X_train_simple["weight_kg"].min(),
    X_train_simple["weight_kg"].max(),
    100
)

# Grafik için DataFrame oluşturulması
line_data = pd.DataFrame({
    "weight_kg": weight_range
})

# Regresyon doğrusu için tahminler
line_predictions = model.predict(line_data)

# Grafik oluşturulması
plt.figure(figsize=(10, 6))

# Gerçek eğitim verileri
plt.scatter(
    X_train_simple["weight_kg"],
    y_train,
    color="royalblue",
    alpha=0.6,
    label="Gerçek Eğitim Verileri"
)

# Regresyon doğrusu
plt.plot(
    weight_range,
    line_predictions,
    color="red",
    linewidth=2.5,
    label="Regresyon Doğrusu"
)

plt.title("Simple Linear Regression - Yakıt Tüketimi")
plt.xlabel("Araç Ağırlığı (kg)")
plt.ylabel("Yakıt Tüketimi (L/100 km)")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

# Grafiğin kaydedilmesi
plt.savefig(
    REPORTS_DIR / "simple_linear_regression.png",
    dpi=300
)

plt.close()

print("\nRegresyon grafigi kaydedildi.")

# Modelin kaydedileceği dosya yolu
MODEL_PATH = (
    MODELS_DIR / "simple_linear_regression.joblib"
)

# Eğitilmiş modelin kaydedilmesi
joblib.dump(model, MODEL_PATH)

print("\nMODEL KAYDEDILDI")
print("-" * 40)

print("Model dosyasi:")
print(MODEL_PATH)

# Model performans tablosu
results = pd.DataFrame({
    "model": ["Simple Linear Regression"],
    "feature_count": [1],
    "cv_folds": [5],
    "mae": [mae],
    "mse": [mse],
    "rmse": [rmse],
    "r2": [r2],
    "rmse_std": [rmse_std]
})

# Performans sonuçlarının kaydedilmesi
results.to_csv(
    REPORTS_DIR / "simple_linear_regression_metrics.csv",
    index=False
)

print("\nPERFORMANS SONUCLARI KAYDEDILDI.")

print(results.round(4).to_string(index=False))

print("\n" + "=" * 60)
print("SIMPLE LINEAR REGRESSION TAMAMLANDI!")
print("=" * 60)

