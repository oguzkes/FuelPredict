import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Veri klasörü
DATA_DIR = BASE_DIR / "data"

# Model klasörü
MODELS_DIR = BASE_DIR / "models"

# Rapor klasörü
REPORTS_DIR = BASE_DIR / "reports"

# Yeni model dosyasının yolu
BEST_MODEL_PATH = MODELS_DIR / "best_model.joblib"

# Model bilgi dosyasının yolu
MODEL_INFO_PATH = MODELS_DIR / "model_info.json"

print("=" * 60)
print("FUELPREDICT - EN BASARILI MODELI KAYDETME")
print("=" * 60)

# Model karşılaştırma sonuçlarının okunması
comparison = pd.read_csv(
    REPORTS_DIR / "model_comparison.csv"
)

# RMSE değerine göre sıralama
comparison = comparison.sort_values(
    by="rmse",
    ascending=True
).reset_index(drop=True)

# En başarılı modelin bilgileri
best_row = comparison.iloc[0]

best_model_name = best_row["model"]

print("\nMODEL KARSILASTIRMA SONUCLARI")
print("-" * 40)

print(comparison.round(4).to_string(index=False))

print("\nSecilen model:", best_model_name)

# Model isimleri ve dosya adları
model_files = {
    "Simple Linear Regression":
        "simple_linear_regression.joblib",

    "Multiple Linear Regression":
        "multiple_linear_regression.joblib",

    "Polynomial Regression":
        "polynomial_regression.joblib"
}

# Seçilen modelin orijinal dosya yolu
source_model_path = (
    MODELS_DIR / model_files[best_model_name]
)

# Eğitilmiş modelin yüklenmesi
best_model = joblib.load(source_model_path)

print("\nEN BASARILI MODEL YUKLENDI")
print("-" * 40)

print("Model:", best_model_name)
print("Kaynak dosya:", source_model_path.name)

# Modelin beklediği giriş özellikleri
feature_columns = (
    best_model.feature_names_in_.tolist()
)

# Eğitim verilerinin okunması
X_train = pd.read_csv(
    DATA_DIR / "X_train.csv"
)

# Modelin kullandığı eğitim özellikleri
X_train_selected = X_train[feature_columns]

print("\nMODEL GIRIS OZELLIKLERI")
print("-" * 40)

print("Ozellik sayisi:", len(feature_columns))

for feature in feature_columns:
    print(feature)

# Özelliklerin eğitim verilerindeki sınırları
input_ranges = {}

for feature in feature_columns:

    input_ranges[feature] = {
        "min": float(X_train[feature].min()),

        "max": float(X_train[feature].max()),

        "median": float(X_train[feature].median())
    }

# Geçerli silindir sayılarının belirlenmesi
if "cylinders" in feature_columns:

    input_ranges["cylinders"]["allowed_values"] = [
        int(value)
        for value in sorted(
            X_train["cylinders"].unique()
        )
    ]

print("\nMODEL GIRIS SINIRLARI")
print("-" * 40)

for feature, limits in input_ranges.items():
    print(feature, ":", limits)

# Bağımsız test performansının okunması
test_results = pd.read_csv(
    REPORTS_DIR / "best_model_test_metrics.csv"
)

test_row = test_results.iloc[0]

# Model isimlerinin eşleşme kontrolü
if test_row["model"] != best_model_name:

    raise ValueError(
        "Secilen model ile test modeli eslesmiyor."
    )

print("\nBAGIMSIZ TEST SONUCLARI")
print("-" * 40)

print(test_results.round(4).to_string(index=False))

# Model bilgilerinin hazırlanması
model_info = {

    "project_name": "FuelPredict",

    "model_name": best_model_name,

    "model_file": "best_model.joblib",

    "target_column": "fuel_consumption",

    "target_unit": "L/100 km",

    "feature_columns": feature_columns,

    "feature_count": len(feature_columns),

    "training_samples": len(X_train),

    "test_samples": int(test_row["test_samples"]),

    "input_ranges": input_ranges,

    "cross_validation": {

        "folds": int(best_row["cv_folds"]),

        "mae": float(best_row["mae"]),

        "mse": float(best_row["mse"]),

        "rmse": float(best_row["rmse"]),

        "r2": float(best_row["r2"])
    },

    "test_performance": {

        "mae": float(test_row["mae"]),

        "mse": float(test_row["mse"]),

        "rmse": float(test_row["rmse"]),

        "r2": float(test_row["r2"])
    },

    "dataset": "UCI Auto MPG",

    "dataset_year_range": "1970-1982"
}

print("\nMODEL BILGILERI HAZIRLANDI.")

# En başarılı modelin kaydedilmesi
joblib.dump(
    best_model,
    BEST_MODEL_PATH
)

print("\nEN BASARILI MODEL KAYDEDILDI")
print("-" * 40)

print("Dosya:", BEST_MODEL_PATH)

# Model bilgilerinin JSON dosyasına kaydedilmesi
with open(
    MODEL_INFO_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        model_info,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

print("\nMODEL BILGI DOSYASI KAYDEDILDI")
print("-" * 40)

print("Dosya:", MODEL_INFO_PATH)

# Kaydedilen modelin yeniden yüklenmesi
loaded_model = joblib.load(BEST_MODEL_PATH)

# JSON bilgilerinin yeniden okunması
with open(
    MODEL_INFO_PATH,
    "r",
    encoding="utf-8"
) as file:

    loaded_info = json.load(file)

# Giriş özelliklerinin kontrol edilmesi
if (
    loaded_model.feature_names_in_.tolist()
    != loaded_info["feature_columns"]
):

    raise ValueError(
        "Model ve JSON ozellikleri eslesmiyor."
    )

# Eğitim verilerinden örnek araç seçilmesi
sample_car = X_train_selected.iloc[[0]]

# Orijinal modelin tahmini
original_prediction = best_model.predict(
    sample_car
)[0]

# Kaydedilen modelin tahmini
loaded_prediction = loaded_model.predict(
    sample_car
)[0]

# Tahminlerin karşılaştırılması
predictions_match = np.isclose(
    original_prediction,
    loaded_prediction
)

if not predictions_match:

    raise ValueError(
        "Kaydedilen modelin tahmini eslesmiyor."
    )

print("\nMODEL KAYIT TESTI")
print("-" * 40)

print("\nOrnek arac bilgileri:")
print(sample_car.round(2))

print(
    "\nOrijinal model tahmini:",
    round(original_prediction, 4)
)

print(
    "Kaydedilen model tahmini:",
    round(loaded_prediction, 4)
)

print("Tahminler uyumlu mu?:", predictions_match)

print("Model kayit testi basarili.")

# Genel sonuçların gösterilmesi
print("\n" + "=" * 60)
print("FUELPREDICT - UYGULAMAYA HAZIR MODEL")
print("=" * 60)

print("Secilen model:", loaded_info["model_name"])

print("Ozellik sayisi:", loaded_info["feature_count"])

print("Egitim kaydi:", loaded_info["training_samples"])

print("Test kaydi:", loaded_info["test_samples"])

print("\nCAPRAZ DOGRULAMA PERFORMANSI")
print("-" * 40)

print(
    "CV RMSE:",
    round(loaded_info["cross_validation"]["rmse"], 4)
)

print(
    "CV R2:",
    round(loaded_info["cross_validation"]["r2"], 4)
)

print("\nBAGIMSIZ TEST PERFORMANSI")
print("-" * 40)

print(
    "Test MAE:",
    round(loaded_info["test_performance"]["mae"], 4)
)

print(
    "Test RMSE:",
    round(loaded_info["test_performance"]["rmse"], 4)
)

print(
    "Test R2:",
    round(loaded_info["test_performance"]["r2"], 4)
)

print("\nOlusturulan dosyalar:")
print("best_model.joblib")
print("model_info.json")

print("\n" + "=" * 60)
print("MODEL UYGULAMAYA BASARIYLA HAZIRLANDI!")
print("=" * 60)

