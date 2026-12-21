import pandas as pd
import matplotlib.pyplot as plt
import joblib

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import (
    PolynomialFeatures,
    StandardScaler
)
from sklearn.pipeline import Pipeline
from sklearn.model_selection import (
    KFold,
    cross_validate,
    cross_val_predict
)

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
print("FUELPREDICT - POLYNOMIAL REGRESSION")
print("=" * 60)

# Eğitim verilerinin okunması
X_train = pd.read_csv(
    DATA_DIR / "X_train.csv"
)

y_train = pd.read_csv(
    DATA_DIR / "y_train.csv"
)["fuel_consumption"]

print("\nEGITIM VERILERI OKUNDU")

print("X_train boyutu:", X_train.shape)
print("y_train boyutu:", y_train.shape)

print("\nIlk 5 egitim kaydi:")
print(X_train.head().round(2))

# Kullanılacak bağımsız değişkenler
feature_columns = [
    "engine_size_cc",
    "horsepower",
    "weight_kg",
    "cylinders"
]

# Polinom regresyonu için giriş verileri
X_train_poly = X_train[feature_columns]

print("\nBAGIMSIZ DEGISKENLER")
print("-" * 40)

print(feature_columns)

print("Bagimsiz degisken sayisi:",
      len(feature_columns))

print("X_train_poly boyutu:",
      X_train_poly.shape)

# Polinom derecesi
degree = 2

# Polynomial Regression modelinin oluşturulması
model = Pipeline([
    ("scaler", StandardScaler()),

    ("poly", PolynomialFeatures(
        degree=degree,
        include_bias=False
    )),

    ("regression", LinearRegression())
])

print("\nPOLYNOMIAL REGRESSION MODELI OLUSTURULDU.")

print("Polinom derecesi:", degree)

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
    X_train_poly,
    y_train,
    cv=cv,
    scoring=scoring,
    return_train_score=True
)

print("\nCAPRAZ DOGRULAMA TAMAMLANDI.")

# Ortalama doğrulama sonuçları
mae = -cv_results["test_mae"].mean()
mse = -cv_results["test_mse"].mean()
rmse = -cv_results["test_rmse"].mean()
r2 = cv_results["test_r2"].mean()

# RMSE standart sapması
rmse_std = cv_results["test_rmse"].std()

# Ortalama eğitim RMSE değeri
train_rmse = -cv_results["train_rmse"].mean()

print("\nMODEL PERFORMANS SONUCLARI")
print("-" * 40)

print("Ortalama MAE:", round(mae, 4))
print("Ortalama MSE:", round(mse, 4))
print("Ortalama RMSE:", round(rmse, 4))
print("Ortalama R2:", round(r2, 4))
print("RMSE Standart Sapma:",
      round(rmse_std, 4))

print("\nOVERFITTING KONTROLU")
print("-" * 40)

print("Egitim RMSE:", round(train_rmse, 4))
print("Dogrulama RMSE:", round(rmse, 4))
print("RMSE farki:", round(rmse - train_rmse, 4))

# Modelin bütün eğitim verileriyle eğitilmesi
model.fit(
    X_train_poly,
    y_train
)

print("\nMODEL BASARIYLA EGITILDI.")

# Pipeline içerisindeki polinom dönüşümü
poly_transformer = model.named_steps["poly"]

# Pipeline içerisindeki regresyon modeli
regression_model = model.named_steps["regression"]

# Oluşturulan özelliklerin isimleri
polynomial_feature_names = (
    poly_transformer.get_feature_names_out(
        feature_columns
    )
)

print("\nPOLINOM OZELLIKLERI")
print("-" * 40)

print("Orijinal ozellik sayisi:",
      len(feature_columns))

print("Polinom sonrasi ozellik sayisi:",
      len(polynomial_feature_names))

for feature in polynomial_feature_names:
    print(feature)

# Sabit terim
intercept = regression_model.intercept_

# Regresyon katsayıları
coefficients = regression_model.coef_

print("\nPOLINOM REGRESYON KATSAYILARI")
print("-" * 40)

print("Sabit terim:", round(intercept, 6))

# Özellik ve katsayıların eşleştirilmesi
for feature, coefficient in zip(
    polynomial_feature_names,
    coefficients
):
    print(
        feature,
        ":",
        round(coefficient, 6)
    )

# Örnek araç bilgileri
new_car = pd.DataFrame({
    "engine_size_cc": [1600],
    "horsepower": [90],
    "weight_kg": [1250],
    "cylinders": [4]
})

# Sütun sırasının korunması
new_car = new_car[feature_columns]

# Yakıt tüketimi tahmini
prediction = model.predict(new_car)[0]

print("\nORNEK ARAC TAHMINI")
print("-" * 40)

print("Motor hacmi: 1600 cc")
print("Motor gucu: 90 HP")
print("Arac agirligi: 1250 kg")
print("Silindir sayisi: 4")

print(
    "\nTahmini yakit tuketimi:",
    round(prediction, 2),
    "L/100 km"
)

# Çapraz doğrulama tahminleri
cv_predictions = cross_val_predict(
    model,
    X_train_poly,
    y_train,
    cv=cv
)

# Grafik sınırlarının belirlenmesi
min_value = min(
    y_train.min(),
    cv_predictions.min()
)

max_value = max(
    y_train.max(),
    cv_predictions.max()
)

# Grafik oluşturulması
plt.figure(figsize=(8, 8))

# Gerçek ve tahmin edilen değerler
plt.scatter(
    y_train,
    cv_predictions,
    color="seagreen",
    alpha=0.6,
    label="Dogrulama Tahminleri"
)

# İdeal tahmin doğrusu
plt.plot(
    [min_value, max_value],
    [min_value, max_value],
    color="red",
    linestyle="--",
    linewidth=2,
    label="Ideal Tahmin"
)

plt.title(
    "Polynomial Regression - Gercek ve Tahmin"
)

plt.xlabel("Gerçek Yakıt Tüketimi (L/100 km)")
plt.ylabel("Tahmini Yakıt Tüketimi (L/100 km)")

plt.xlim(min_value, max_value)
plt.ylim(min_value, max_value)

plt.gca().set_aspect(
    "equal",
    adjustable="box"
)

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

# Grafiğin kaydedilmesi
plt.savefig(
    REPORTS_DIR /
    "polynomial_regression_predictions.png",
    dpi=300
)

plt.close()

print("\nTahmin karsilastirma grafigi kaydedildi.")

# Modelin kaydedileceği dosya yolu
MODEL_PATH = (
    MODELS_DIR /
    "polynomial_regression.joblib"
)

# Eğitilmiş Pipeline modelinin kaydedilmesi
joblib.dump(model, MODEL_PATH)

print("\nMODEL KAYDEDILDI")
print("-" * 40)

print("Model dosyasi:")
print(MODEL_PATH)

# Model performans tablosu
results = pd.DataFrame({
    "model": ["Polynomial Regression"],
    "feature_count": [4],
    "cv_folds": [5],
    "mae": [mae],
    "mse": [mse],
    "rmse": [rmse],
    "r2": [r2],
    "rmse_std": [rmse_std]
})

# Performans sonuçlarının kaydedilmesi
results.to_csv(
    REPORTS_DIR /
    "polynomial_regression_metrics.csv",
    index=False
)

print("\nPERFORMANS SONUCLARI KAYDEDILDI.")

print(results.round(4).to_string(index=False))

print("\n" + "=" * 60)
print("POLYNOMIAL REGRESSION TAMAMLANDI!")
print("=" * 60)

