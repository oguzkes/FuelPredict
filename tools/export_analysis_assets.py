import csv
import json
import math
import shutil
import sys

from pathlib import Path


# Python proje konumunun alınması
if len(sys.argv) != 2:
    raise SystemExit(
        "Python proje klasorunun adresini giriniz."
    )

PYTHON_PROJECT = Path(sys.argv[1]).resolve()

# Flutter proje klasörü
FLUTTER_PROJECT = Path(__file__).resolve().parent.parent

# Dosya yolları
REPORTS_DIR = PYTHON_PROJECT / "reports"

ASSETS_DIR = FLUTTER_PROJECT / "assets"

ANALYSIS_DIR = ASSETS_DIR / "analysis"

ANALYSIS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

COMPARISON_PATH = REPORTS_DIR / "model_comparison.csv"

MODEL_PATH = ASSETS_DIR / "mobile_model.json"

OUTPUT_PATH = ANALYSIS_DIR / "model_comparison.json"


print("=" * 60)
print("FUELPREDICT - ANALYSIS EXPORT")
print("=" * 60)


# Mobil model bilgilerinin okunması
with open(
    MODEL_PATH,
    "r",
    encoding="utf-8-sig"
) as file:
    mobile_model = json.load(file)

selected_model = mobile_model["model_name"]


# Orijinal mobil modelin kontrol edilmesi
original_model_path = (
    PYTHON_PROJECT / "models" / "mobile_model.json"
)

with open(
    original_model_path,
    "r",
    encoding="utf-8-sig"
) as file:
    original_model = json.load(file)

if original_model != mobile_model:
    raise ValueError(
        "Python ve Flutter model dosyalari uyusmuyor."
    )


# Model karşılaştırma sonuçlarının okunması
comparison_results = []

with open(
    COMPARISON_PATH,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        result = {
            "model": row["model"],
            "feature_count": int(row["feature_count"]),
            "cv_folds": int(row["cv_folds"]),
            "mae": float(row["mae"]),
            "mse": float(row["mse"]),
            "rmse": float(row["rmse"]),
            "r2": float(row["r2"]),
            "rmse_std": float(row["rmse_std"])
        }

        # Sayısal değerlerin kontrolü
        for metric in [
            "mae",
            "mse",
            "rmse",
            "r2",
            "rmse_std"
        ]:
            if not math.isfinite(result[metric]):
                raise ValueError(
                    f"Gecersiz metrik: {metric}"
                )

        comparison_results.append(result)


# Beklenen modellerin kontrol edilmesi
expected_models = {
    "Simple Linear Regression",
    "Multiple Linear Regression",
    "Polynomial Regression"
}

actual_models = {
    item["model"]
    for item in comparison_results
}

if (
    len(comparison_results) != 3
    or actual_models != expected_models
):
    raise ValueError(
        "Model karsilastirma kayitlari eksik."
    )


# RMSE değerine göre sıralama
comparison_results.sort(
    key=lambda item: item["rmse"]
)


# Seçilen modelin kontrol edilmesi
selected_result = next(
    (
        item
        for item in comparison_results
        if item["model"] == selected_model
    ),
    None
)

if selected_result is None:
    raise ValueError(
        "Secilen model karsilastirma dosyasinda yok."
    )

if not math.isclose(
    selected_result["rmse"],
    comparison_results[0]["rmse"],
    rel_tol=1e-12,
    abs_tol=1e-12
):
    raise ValueError(
        "Mobil model en dusuk CV RMSE ile uyusmuyor."
    )


# Kopyalanacak grafik dosyaları
graph_files = {
    "rmse_comparison.png": [
        "rmse_comparison.png",
        "model_comparison_rmse.png"
    ],

    "r2_comparison.png": [
        "r2_comparison.png",
        "model_comparison_r2.png"
    ],

    "best_model_test_predictions.png": [
        "best_model_test_predictions.png"
    ]
}


# Grafiklerin kaynak dosyalarını belirleme
graph_sources = {}

for target_name, possible_names in graph_files.items():

    source = next(
        (
            REPORTS_DIR / name
            for name in possible_names
            if (REPORTS_DIR / name).is_file()
        ),
        None
    )

    if source is None:
        raise FileNotFoundError(
            f"Grafik bulunamadi: {target_name}"
        )

    graph_sources[target_name] = source


# Analiz JSON dosyasının hazırlanması
analysis_data = {
    "schema_version": 1,

    "selected_model": selected_model,

    "selection_metric": "cv_rmse",

    "models": comparison_results
}


# JSON dosyasının kaydedilmesi
with open(
    OUTPUT_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        analysis_data,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )


# Grafiklerin Flutter projesine kopyalanması
for target_name, source in graph_sources.items():

    destination = ANALYSIS_DIR / target_name

    shutil.copy2(
        source,
        destination
    )

    print("Grafik kopyalandi:", target_name)


# Model sonuçlarının gösterilmesi
print("\nMODEL KARSILASTIRMA SONUCLARI")

for result in comparison_results:

    print(
        result["model"],
        "| RMSE:", round(result["rmse"], 4),
        "| R2:", round(result["r2"], 4)
    )


# Genel sonuçlar
print("\nSecilen model:", selected_model)

print("Model sayisi:", len(comparison_results))

print("Grafik sayisi:", len(graph_sources))

print("JSON dosyasi:", OUTPUT_PATH)

print("\n" + "=" * 60)
print("ANALYSIS EXPORT TAMAMLANDI!")
print("=" * 60)