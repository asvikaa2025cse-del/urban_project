import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from scipy import stats
from ..models import CityData, AnomalyLog

class AnomalyService:
    @staticmethod
    def detect_anomalies():
        cities = CityData.objects.all()
        if not cities:
            return []

        # Prepare data
        data = []
        for city in cities:
            data.append({
                'city': city.city_name,
                'population_density': city.population_density,
                'housing_units': city.housing_units,
                'migration_rate': city.migration_rate,
                'construction_rate': city.construction_rate
            })

        df = pd.DataFrame(data)

        anomalies = []

        # Z-score detection
        zscore_anomalies = AnomalyService._zscore_detection(df)
        anomalies.extend(zscore_anomalies)

        # IQR detection
        iqr_anomalies = AnomalyService._iqr_detection(df)
        anomalies.extend(iqr_anomalies)

        # Isolation Forest
        if_anomalies = AnomalyService._isolation_forest_detection(df)
        anomalies.extend(if_anomalies)

        # Remove duplicates and save to DB
        unique_anomalies = AnomalyService._deduplicate_anomalies(anomalies)

        for anomaly in unique_anomalies:
            AnomalyLog.objects.create(
                city=anomaly['city'],
                anomaly_type=anomaly['type'],
                anomaly_score=anomaly['score'],
                narrative=anomaly['narrative']
            )

        return unique_anomalies

    @staticmethod
    def _zscore_detection(df):
        anomalies = []
        numeric_cols = ['population_density', 'housing_units', 'migration_rate', 'construction_rate']

        for col in numeric_cols:
            z_scores = np.abs(stats.zscore(df[col]))
            outlier_indices = np.where(z_scores > 3)[0]  # 3 standard deviations

            for idx in outlier_indices:
                city = df.iloc[idx]['city']
                score = z_scores[idx]
                value = df.iloc[idx][col]

                narrative = AnomalyService._generate_narrative(city, col, value, 'zscore')
                anomalies.append({
                    'city': city,
                    'type': 'zscore',
                    'score': float(score),
                    'narrative': narrative
                })

        return anomalies

    @staticmethod
    def _iqr_detection(df):
        anomalies = []
        numeric_cols = ['population_density', 'housing_units', 'migration_rate', 'construction_rate']

        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]

            for _, row in outliers.iterrows():
                city = row['city']
                value = row[col]
                score = abs(value - df[col].median()) / IQR  # Normalized score

                narrative = AnomalyService._generate_narrative(city, col, value, 'iqr')
                anomalies.append({
                    'city': city,
                    'type': 'iqr',
                    'score': float(score),
                    'narrative': narrative
                })

        return anomalies

    @staticmethod
    def _isolation_forest_detection(df):
        anomalies = []
        numeric_cols = ['population_density', 'housing_units', 'migration_rate', 'construction_rate']

        # Fit Isolation Forest
        clf = IsolationForest(contamination=0.1, random_state=42)
        features = df[numeric_cols]
        predictions = clf.fit_predict(features)
        scores = clf.decision_function(features)

        outlier_indices = np.where(predictions == -1)[0]

        for idx in outlier_indices:
            city = df.iloc[idx]['city']
            score = -scores[idx]  # Convert to positive anomaly score

            # Find which feature is most anomalous
            feature_scores = {}
            for col in numeric_cols:
                feature_scores[col] = abs(df.iloc[idx][col] - df[col].mean()) / df[col].std()

            most_anomalous_feature = max(feature_scores, key=feature_scores.get)
            value = df.iloc[idx][most_anomalous_feature]

            narrative = AnomalyService._generate_narrative(city, most_anomalous_feature, value, 'isolation_forest')
            anomalies.append({
                'city': city,
                'type': 'isolation_forest',
                'score': float(score),
                'narrative': narrative
            })

        return anomalies

    @staticmethod
    def _generate_narrative(city, feature, value, method):
        feature_names = {
            'population_density': 'population density',
            'housing_units': 'housing units',
            'migration_rate': 'migration rate',
            'construction_rate': 'construction rate'
        }

        narratives = {
            'population_density': f"🚨 {city}: Extremely {'high' if value > 5000 else 'low'} population density of {value:.0f} people/sq km",
            'housing_units': f"🏠 {city}: {'Excessive' if value > 1000000 else 'Severely lacking'} housing units ({value:,})",
            'migration_rate': f"👥 {city}: {'Explosive' if value > 5 else 'Negative'} migration rate of {value:.1f}%",
            'construction_rate': f"🏗️ {city}: {'Booming' if value > 10 else 'Stagnant'} construction growth at {value:.1f}%"
        }

        return narratives.get(feature, f"⚠️ {city}: Anomalous {feature_names.get(feature, feature)} detected")

    @staticmethod
    def _deduplicate_anomalies(anomalies):
        seen = set()
        unique = []
        for anomaly in anomalies:
            key = (anomaly['city'], anomaly['type'])
            if key not in seen:
                seen.add(key)
                unique.append(anomaly)
        return unique