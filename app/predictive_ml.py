import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression

class HealthPredictor:
    def __init__(self, csv_file_path):
        self.csv_file_path = csv_file_path

    def load_data(self):
        """Membaca data rekam medis & aesthetic pasien dari CSV"""
        try:
            df = pd.read_csv(self.csv_file_path)
            for col in ['TB', 'BB', 'BMI', 'UsiaThn']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            return df.dropna(subset=['TB', 'BB'])
        except Exception:
            return pd.DataFrame()

    def train_aesthetic_skin_model(self, usia, hidrasi_skor, akne_skor, uv_damage_skor):
        """
        Algoritma ML Random Forest untuk memprediksi Tingkat Risiko Kesehatan Kulit Wajah & Penuaan Dini.
        """
        # Rule Base Dynamic Synthetic Learning Set untuk Aesthetic
        X_train = np.array([
            [20, 80, 10, 10],  # Low Risk (Muda, Hidrasi Baik, Akne/UV Low)
            [25, 70, 30, 25],  # Low Risk
            [30, 50, 50, 40],  # Moderate Risk
            [35, 40, 60, 55],  # Moderate Risk
            [45, 30, 80, 75],  # High Risk (Penuaan/Flek Tinggi)
            [50, 25, 85, 80]   # High Risk
        ])
        y_train = np.array(["Low Risk (Sangat Sehat)", "Low Risk (Sangat Sehat)", "Moderate Risk (Perlu Treatment)", "Moderate Risk (Perlu Treatment)", "High Risk (Penuaan/Flek Tinggi)", "High Risk (Penuaan/Flek Tinggi)"])

        clf = RandomForestClassifier(n_estimators=30, random_state=42)
        clf.fit(X_train, y_train)

        input_patient = np.array([[usia, hidrasi_skor, akne_skor, uv_damage_skor]])
        pred_category = clf.predict(input_patient)[0]
        probabilities = clf.predict_proba(input_patient)[0]

        classes = clf.classes_
        prob_dict = {classes[i]: round(probabilities[i] * 100, 1) for i in range(len(classes))}

        return pred_category, prob_dict

    def predict_patient_risk(self, sistole=120, diastole=80, gula_darah=110, bb=70, tb=168):
        """Fallback Prediksi Risiko Medis Umum"""
        bmi = bb / ((tb / 100) ** 2)
        if bmi >= 30:
            return "High Risk", {"High Risk": 80.0, "Moderate Risk": 15.0, "Low Risk": 5.0}
        elif bmi >= 25:
            return "Moderate Risk", {"High Risk": 20.0, "Moderate Risk": 70.0, "Low Risk": 10.0}
        return "Low Risk", {"High Risk": 5.0, "Moderate Risk": 15.0, "Low Risk": 80.0}