import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent.parent

# Proje klasörleri
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

# Mevcut model dosyaları
MODEL_PATH = MODELS_DIR / "best_model.joblib"

MODEL_INFO_PATH = MODELS_DIR / "model_info.json"

# Yeni mobil model dosyası
MOBILE_MODEL_PATH = MODELS_DIR / "mobile_model.json"

# Mobil model test dosyası
TEST_CASES_PATH = REPORTS_DIR / "mobile_model_test_cases.json"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FUELPREDICT - MOBILE MODEL EXPORT")
print("=" * 60)

# Eğitilmiş modelin yüklenmesi
model = joblib.load(MODEL_PATH)

# Model bilgilerinin okunması
with open(
    MODEL_INFO_PATH,
    "r",
    encoding="utf-8"
) as file:

    model_info = json.load(file)

# Model adı
model_name = model_info["model_name"]

# Giriş özellikleri
feature_columns = model_info["feature_columns"]

feature_count = len(feature_columns)

# Model uyumluluğunun kontrol edilmesi
if model.feature_names_in_.tolist() != feature_columns:

    raise ValueError(
        "Model ve JSON giris bilgileri uyusmuyor."
    )

print("\nMODEL BASARIYLA YUKLENDI")

print("Model adi:", model_name)

print("Ozellik sayisi:", feature_count)

print("Giris ozellikleri:", feature_columns)

# Model türünün belirlenmesi
if isinstance(model, Pipeline):

    model_type = "polynomial"

    # Pipeline aşamalarının alınması
    scaler = model.named_steps["scaler"]

    polynomial = model.named_steps["poly"]

    regression = model.named_steps["regression"]

    # Standardizasyon parametreleri
    scaler_mean = scaler.mean_.tolist()

    scaler_scale = scaler.scale_.tolist()

    # Polinom özelliklerinin üsleri
    powers = polynomial.powers_.tolist()

    # Polinom derecesi
    degree = int(polynomial.degree)

elif isinstance(model, LinearRegression):

    model_type = "linear"

    regression = model

    # Doğrusal modellerde dönüşüm yapılmayacak
    scaler_mean = [0.0] * feature_count

    scaler_scale = [1.0] * feature_count

    # Doğrusal özellikler için birim matris
    powers = np.eye(
        feature_count,
        dtype=int
    ).tolist()

    degree = 1

else:

    raise TypeError(
        "Desteklenmeyen model turu."
    )

# Regresyon katsayıları
coefficients = regression.coef_.tolist()

# Sabit terim
intercept = float(regression.intercept_)

# Parametre sayısının kontrol edilmesi
if len(coefficients) != len(powers):

    raise ValueError(
        "Katsayi ve polinom ozellik sayisi uyusmuyor."
    )

print("\nMODEL PARAMETRELERI")

print("Model turu:", model_type)

print("Polinom derecesi:", degree)

print("Katsayi sayisi:", len(coefficients))

print("Katsayilar:", coefficients)

print("Sabit terim:", intercept)

# Mobil uygulamaya aktarılacak model
mobile_model = {

    "schema_version": 1,

    "project_name": "FuelPredict",

    "model_name": model_name,

    "model_type": model_type,

    "degree": degree,

    "feature_columns": feature_columns,

    "feature_count": feature_count,

    "coefficients": coefficients,

    "intercept": intercept,

    "scaler_mean": scaler_mean,

    "scaler_scale": scaler_scale,

    "powers": powers,

    "input_ranges": model_info["input_ranges"],

    "target_unit": "L/100 km",

    "dataset": model_info["dataset"],

    "dataset_year_range": model_info["dataset_year_range"],

    "training_samples": model_info["training_samples"],

    "test_samples": model_info["test_samples"],

    "cross_validation": model_info["cross_validation"],

    "test_performance": model_info["test_performance"]
}

print("\nMOBIL MODEL BILGILERI HAZIRLANDI.")

# Mobil modelin matematiksel tahmin fonksiyonu
def mobile_predict(input_values, parameters):

    # Giriş değerlerinin NumPy dizisine çevrilmesi
    values = np.array(
        input_values,
        dtype=float
    )

    # Standardizasyon parametreleri
    means = np.array(
        parameters["scaler_mean"],
        dtype=float
    )

    scales = np.array(
        parameters["scaler_scale"],
        dtype=float
    )

    # Standardizasyon işlemi
    standardized_values = (
        values - means
    ) / scales

    # Polinom özelliklerinin oluşturulması
    transformed_features = []

    for power_row in parameters["powers"]:

        feature_value = 1.0

        for value, power in zip(
            standardized_values,
            power_row
        ):

            feature_value *= value ** power

        transformed_features.append(
            feature_value
        )

    # Regresyon katsayıları
    coefficients = np.array(
        parameters["coefficients"],
        dtype=float
    )

    # Tahmin işlemi
    prediction = (
        parameters["intercept"]
        + np.dot(
            coefficients,
            transformed_features
        )
    )

    return float(prediction)

    # Eğitim verilerinin okunması
X_train = pd.read_csv(
    DATA_DIR / "X_train.csv"
)

# Modelin kullandığı sütunların seçilmesi
X_train_selected = X_train[feature_columns]

# Orijinal Python modelinin tahminleri
python_predictions = model.predict(
    X_train_selected
)

# Mobil hesaplama fonksiyonunun tahminleri
mobile_predictions = []

for input_values in X_train_selected.to_numpy():

    prediction = mobile_predict(
        input_values,
        mobile_model
    )

    mobile_predictions.append(prediction)

mobile_predictions = np.array(
    mobile_predictions
)

# Tahminler arasındaki fark
differences = np.abs(
    python_predictions - mobile_predictions
)

max_difference = float(
    differences.max()
)

# Sayısal uyumluluk kontrolü
predictions_match = np.allclose(
    python_predictions,
    mobile_predictions,
    rtol=1e-9,
    atol=1e-8
)

print("\nMOBIL MODEL UYUMLULUK TESTI")

print("Test edilen kayit:", len(X_train_selected))

print(
    "En buyuk tahmin farki:",
    f"{max_difference:.12f}"
)

print("Tahminler uyumlu mu?:", predictions_match)

if not predictions_match:

    raise ValueError(
        "Python ve mobil model tahminleri uyusmuyor."
    )

print("Mobil model uyumluluk testi basarili.")

# Mobil modelin kaydedilmesi
with open(
    MOBILE_MODEL_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        mobile_model,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

# Kaydedilen JSON dosyasının okunması
with open(
    MOBILE_MODEL_PATH,
    "r",
    encoding="utf-8"
) as file:

    loaded_mobile_model = json.load(file)

# JSON kayıt işleminin doğrulanması
if loaded_mobile_model != mobile_model:

    raise ValueError(
        "Mobil JSON kayit kontrolu basarisiz."
    )

print("\nMOBIL MODEL KAYDEDILDI")

print("Dosya:", MOBILE_MODEL_PATH)

print(
    "Dosya boyutu:",
    round(
        MOBILE_MODEL_PATH.stat().st_size / 1024,
        2
    ),
    "KB"
)

# Farklı eğitim kayıtlarının seçilmesi
sample_indices = np.linspace(
    0,
    len(X_train_selected) - 1,
    num=5,
    dtype=int
)

test_cases = []

# Örnek test kayıtlarının oluşturulması
for index in sample_indices:

    sample_car = X_train_selected.iloc[[index]]

    # Orijinal model tahmini
    expected_prediction = float(
        model.predict(sample_car)[0]
    )

    # Kaydedilmiş mobil model tahmini
    mobile_prediction = mobile_predict(
        sample_car.iloc[0].to_numpy(),
        loaded_mobile_model
    )

    # Tahminlerin kontrol edilmesi
    if not np.isclose(
        expected_prediction,
        mobile_prediction,
        rtol=1e-9,
        atol=1e-8
    ):

        raise ValueError(
            "Mobil test kaydi uyusmuyor."
        )

    test_cases.append({

        "inputs": {

            feature: float(
                sample_car.iloc[0][feature]
            )

            for feature in feature_columns
        },

        "expected_prediction": expected_prediction
    })

# Test kayıtlarının kaydedilmesi
with open(
    TEST_CASES_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        test_cases,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

print("\nMOBIL TEST KAYITLARI OLUSTURULDU")

print("Test kaydi sayisi:", len(test_cases))

print("Dosya:", TEST_CASES_PATH)

print("\n" + "=" * 60)
print("FUELPREDICT - MOBILE MODEL EXPORT RESULTS")
print("=" * 60)

print("Secilen model:", model_name)

print("Model turu:", model_type)

print("Giris ozelligi sayisi:", feature_count)

print("Katsayi sayisi:", len(coefficients))

print("Polinom derecesi:", degree)

print("Uyumluluk testi kaydi:", len(X_train_selected))

print("Tahminler uyumlu mu?:", predictions_match)

print(
    "En buyuk tahmin farki:",
    f"{max_difference:.12f}"
)

print("\nOlusturulan dosyalar:")

print("models/mobile_model.json")

print("reports/mobile_model_test_cases.json")

print("\n" + "=" * 60)
print("MOBILE MODEL EXPORT TAMAMLANDI!")
print("=" * 60)

