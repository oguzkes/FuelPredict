import streamlit as st
import pandas as pd
import joblib
import json
import math

from pathlib import Path

# Streamlit sayfa ayarları
st.set_page_config(
    page_title="FuelPredict",
    page_icon="⛽",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Ana proje klasörü
BASE_DIR = Path(__file__).resolve().parent

# Model klasörü
MODELS_DIR = BASE_DIR / "models"

# Rapor klasörü
REPORTS_DIR = BASE_DIR / "reports"

# Model dosyası
MODEL_PATH = MODELS_DIR / "best_model.joblib"

# Model bilgi dosyası
MODEL_INFO_PATH = MODELS_DIR / "model_info.json"

# Model ve model bilgilerinin yüklenmesi
@st.cache_resource
def load_model():

    model = joblib.load(MODEL_PATH)

    with open(
        MODEL_INFO_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        model_info = json.load(file)

    return model, model_info

# Gerekli dosyaların kontrol edilmesi
if not MODEL_PATH.exists():

    st.error("Eğitilmiş model dosyası bulunamadı.")

    st.stop()

if not MODEL_INFO_PATH.exists():

    st.error("Model bilgi dosyası bulunamadı.")

    st.stop()

# Modelin yüklenmesi
try:

    model, model_info = load_model()

except Exception as error:

    st.error("Model yüklenirken bir hata oluştu.")

    st.code(str(error))

    st.stop()

# Model giriş bilgilerinin alınması
feature_columns = model_info["feature_columns"]

input_ranges = model_info["input_ranges"]

# Model ve JSON uyumluluğu
if model.feature_names_in_.tolist() != feature_columns:

    st.error("Model ve giriş bilgileri uyuşmuyor.")

    st.stop()

# Araç özelliklerinin Türkçe isimleri
feature_labels = {

    "engine_size_cc": "Motor Hacmi (cc)",

    "horsepower": "Motor Gücü (HP)",

    "weight_kg": "Araç Ağırlığı (kg)",

    "cylinders": "Silindir Sayısı"
}

# Sayısal girişlerin artış miktarları
feature_steps = {

    "engine_size_cc": 10.0,

    "horsepower": 1.0,

    "weight_kg": 10.0
}

# Uygulama başlığı
st.title("⛽ FuelPredict")

st.subheader(
    "Makine Öğrenmesi Tabanlı "
    "Araç Yakıt Tüketimi Tahmini"
)

st.caption(
    "Araç özelliklerinizi girerek "
    "tahmini yakıt tüketimini hesaplayın."
)

st.warning(
    "Bu uygulama 1970-1982 yıllarına ait araç "
    "verileriyle eğitilmiş akademik bir prototiptir. "
    "Günümüz araçlarında gerçek tüketim farklı olabilir."
)

st.divider()

# Uygulama sekmeleri
tab_prediction, tab_analysis, tab_about = st.tabs([
    "⛽ Tahmin",
    "📊 Model Analizi",
    "ℹ️ Hakkında"
])

# Tahmin sekmesi
with tab_prediction:

    st.header("Araç Bilgileri")

    st.write(
        "Yakıt tüketimini tahmin etmek için "
        "aşağıdaki araç bilgilerini giriniz."
    )

    st.info(
        f"Kullanılan model: "
        f"{model_info['model_name']}"
    )

    # Kullanıcı girişlerinin saklanması
    user_inputs = {}

    # Araç bilgileri formu
    with st.form("fuel_prediction_form"):

        for feature in feature_columns:

            limits = input_ranges[feature]

            # Silindir sayısı için seçim kutusu
            if feature == "cylinders":

                allowed_values = limits["allowed_values"]

                default_value = min(
                    allowed_values,
                    key=lambda value: abs(
                        value - limits["median"]
                    )
                )

                user_inputs[feature] = st.selectbox(
                    feature_labels[feature],
                    options=allowed_values,
                    index=allowed_values.index(
                        default_value
                    )
                )

            # Diğer sayısal girişler
            else:

                user_inputs[feature] = st.number_input(

                    feature_labels[feature],

                    min_value=0.0,

                    value=round(
                        float(limits["median"]), 2
                    ),

                    step=feature_steps[feature],

                    format="%.2f"
                )

                st.caption(
                    f"Eğitim aralığı: "
                    f"{limits['min']:.2f} - "
                    f"{limits['max']:.2f}"
                )

        # Tahmin butonu
        submitted = st.form_submit_button(
            "Yakıt Tüketimini Tahmin Et",
            type="primary"
        )

    # Tahmin butonuna basıldığında
    if submitted:

        # Hata mesajlarının saklanması
        errors = []

        # Kullanıcı girişlerinin kontrol edilmesi
        for feature, value in user_inputs.items():

            limits = input_ranges[feature]

            if not math.isfinite(float(value)):

                errors.append(
                    f"{feature_labels[feature]} "
                    "geçerli bir sayı olmalıdır."
                )

            elif value <= 0:

                errors.append(
                    f"{feature_labels[feature]} "
                    "sıfırdan büyük olmalıdır."
                )

            elif feature == "cylinders":

                if value not in limits["allowed_values"]:

                    errors.append(
                        "Geçersiz silindir sayısı."
                    )

            elif (
                value < limits["min"]
                or value > limits["max"]
            ):

                errors.append(
                    f"{feature_labels[feature]} "
                    f"{limits['min']:.2f} ile "
                    f"{limits['max']:.2f} "
                    "arasında olmalıdır."
                )

        # Hata varsa kullanıcıya gösterilmesi
        if errors:

            for error in errors:

                st.error(error)

        # Hata yoksa tahmin yapılması
        else:

            # Kullanıcı bilgilerinin DataFrame'e çevrilmesi
            input_data = pd.DataFrame(
                [user_inputs],
                columns=feature_columns
            )

            try:

                # Yakıt tüketimi tahmini
                prediction = float(
                    model.predict(input_data)[0]
                )

                # Tahminin geçerlilik kontrolü
                if (
                    not math.isfinite(prediction)
                    or prediction <= 0
                ):

                    st.error(
                        "Model geçerli bir yakıt tüketimi "
                        "tahmini üretemedi."
                    )

                else:

                    st.divider()

                    st.success(
                        "Yakıt tüketimi başarıyla tahmin edildi."
                    )

                    st.metric(
                        label="Tahmini Yakıt Tüketimi",

                        value=f"{prediction:.2f} L/100 km"
                    )

                    st.write(
                        f"Model, bu aracın 100 kilometrede "
                        f"yaklaşık {prediction:.2f} litre "
                        "yakıt tüketeceğini tahmin etmektedir."
                    )

                    st.caption(
                        "Bu değer gerçek bir araç ölçümü "
                        "değil, model tahminidir."
                    )

            except Exception:

                st.error(
                    "Tahmin sırasında bir hata oluştu."
                )


# Model analizi sekmesi
with tab_analysis:

    st.header("Model Performans Analizi")

    st.write(
        "Üç regresyon yaklaşımının performansları "
        "karşılaştırılmış ve en düşük çapraz "
        "doğrulama RMSE değerine sahip model seçilmiştir."
    )

    st.subheader("Seçilen Model")

    st.success(model_info["model_name"])

    # Bağımsız test performansı
    test_metrics = model_info["test_performance"]

    st.subheader("Bağımsız Test Sonuçları")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Test MAE",
            f"{test_metrics['mae']:.4f}"
        )

        st.metric(
            "Test RMSE",
            f"{test_metrics['rmse']:.4f}"
        )

    with col2:

        st.metric(
            "Test MSE",
            f"{test_metrics['mse']:.4f}"
        )

        st.metric(
            "Test R²",
            f"{test_metrics['r2']:.4f}"
        )

    st.caption(
        "MAE ve RMSE birimi L/100 km, "
        "MSE birimi (L/100 km)²'dir. "
        "R² bir doğruluk yüzdesi değildir."
    )

    st.write(
        f"Eğitim verisi: "
        f"{model_info['training_samples']} araç"
    )

    st.write(
        f"Bağımsız test verisi: "
        f"{model_info['test_samples']} araç"
    )

    st.divider()

    # Model karşılaştırma tablosu
    st.subheader("Model Karşılaştırması")

    st.caption(
        "5 katlı çapraz doğrulama sonuçları"
    )

    comparison_path = (
        REPORTS_DIR / "model_comparison.csv"
    )

    if comparison_path.exists():

        comparison = pd.read_csv(
            comparison_path
        )

        # Gösterilecek sütunların seçilmesi
        comparison_display = comparison[[
            "model",
            "mae",
            "mse",
            "rmse",
            "r2"
        ]].copy()

        # Sütun isimlerinin düzenlenmesi
        comparison_display.columns = [
            "Model",
            "MAE",
            "MSE",
            "RMSE",
            "R²"
        ]

        # Tablonun gösterilmesi
        st.dataframe(
            comparison_display.round(4),
            hide_index=True
        )

    else:

        st.warning(
            "Model karşılaştırma dosyası bulunamadı."
        )

    st.divider()


    # Model karşılaştırma grafikleri
    st.subheader("Performans Grafikleri")

    graph_files = {

        "RMSE Karşılaştırması":
            "rmse_comparison.png",

        "R² Karşılaştırması":
            "r2_comparison.png",

        "Bağımsız Test Tahminleri":
            "best_model_test_predictions.png"
    }

    # Grafiklerin gösterilmesi
    for graph_title, graph_file in graph_files.items():

        graph_path = REPORTS_DIR / graph_file

        st.markdown(f"#### {graph_title}")

        if graph_path.exists():

            st.image(
                str(graph_path),
                caption=graph_title
            )

        else:

            st.warning(
                f"{graph_title} grafiği bulunamadı."
            )

    st.divider()

# Proje hakkında sekmesi
with tab_about:

    st.header("FuelPredict Hakkında")

    st.subheader("Projenin Amacı")

    st.write(
        "FuelPredict, araçların teknik özelliklerini "
        "kullanarak yakıt tüketimini tahmin eden "
        "makine öğrenmesi tabanlı bir uygulamadır."
    )

    st.subheader("Kullanılan Veri Seti")

    st.write("Veri seti: UCI Auto MPG")

    st.write("Orijinal kayıt sayısı: 398")

    st.write("Temizlenmiş kayıt sayısı: 392")

    st.write("Araç model yılları: 1970-1982")

    st.markdown(
        "[UCI Auto MPG Veri Seti]"
        "(https://archive.ics.uci.edu/dataset/9/auto-mpg)"
    )

    st.subheader("Makine Öğrenmesi Yöntemleri")

    st.markdown("""
- Simple Linear Regression
- Multiple Linear Regression
- Polynomial Regression (Degree 2)
    """)

    st.subheader("Kullanılan Teknolojiler")

    st.markdown("""
- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Joblib
- Streamlit
    """)

    st.subheader("Projenin Sınırlılıkları")

    st.write(
        "Model, 1970-1982 yıllarına ait araçların "
        "yakıt ekonomisi verileriyle eğitilmiştir."
    )

    st.write(
        "Sürüş alışkanlıkları, trafik, yol koşulları, "
        "hava durumu ve güncel motor teknolojileri "
        "modelde doğrudan değerlendirilmemektedir."
    )

    st.write(
        "Bu nedenle uygulama gerçek yakıt tüketimini "
        "kesin olarak belirleyen bir sistem değil, "
        "akademik bir tahmin prototipidir."
    )

    st.subheader("Akademik Bilgiler")

    st.write("Üniversite: Giresun Üniversitesi")

    st.write("Bölüm: Bilgisayar Mühendisliği")

    st.write("Ders: Makine Öğrenmesi")

    st.write("Proje: FuelPredict")

    st.divider()

# Uygulama alt bilgi bölümü
st.divider()

st.caption(
    "FuelPredict | Giresun Üniversitesi | "
    "Bilgisayar Mühendisliği"
)

st.caption(
    "2026 - Makine Öğrenmesi Dersi Projesi"
)

