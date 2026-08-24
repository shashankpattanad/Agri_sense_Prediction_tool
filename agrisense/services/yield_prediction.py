from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd
from django.conf import settings
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from agrisense.models import CropHistory


MODEL_FILENAME = "yield_model.joblib"


def _model_path():
    model_dir = Path(settings.MODEL_DIR)
    model_dir.mkdir(parents=True, exist_ok=True)
    return model_dir / MODEL_FILENAME


def train_and_save_yield_model():
    records = list(CropHistory.objects.order_by("year"))
    if len(records) < 6:
        raise ValueError("At least 6 crop history records are required to train the yield model.")

    frame = pd.DataFrame(
        [
            {
                "location": row.location,
                "season": row.season,
                "crop_name": row.crop_name,
                "area_acres": row.area_acres,
                "soil_ph": row.soil_ph,
                "rainfall_mm": row.rainfall_mm,
                "avg_temperature_c": row.avg_temperature_c,
                "humidity": row.humidity,
                "yield_tons": row.yield_tons,
            }
            for row in records
        ]
    )

    features = [
        "location",
        "season",
        "crop_name",
        "area_acres",
        "soil_ph",
        "rainfall_mm",
        "avg_temperature_c",
        "humidity",
    ]
    target = "yield_tons"

    transformer = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                ["location", "season", "crop_name"],
            ),
        ],
        remainder="passthrough",
    )
    pipeline = Pipeline(
        steps=[
            ("transform", transformer),
            ("model", RandomForestRegressor(n_estimators=300, random_state=42)),
        ]
    )
    pipeline.fit(frame[features], frame[target])

    payload = {
        "pipeline": pipeline,
        "trained_at": datetime.now(UTC).isoformat(),
        "records": len(frame),
        "version": "1.0",
    }
    model_path = _model_path()
    joblib.dump(payload, model_path)
    return model_path, len(frame)


def _load_model_bundle():
    model_path = _model_path()
    if not model_path.exists():
        return None
    return joblib.load(model_path)


def _heuristic_yield(assessment, crop_name):
    tons_per_acre = {
        "Rice": 3.2,
        "Wheat": 2.7,
        "Maize": 2.9,
        "Cotton": 2.1,
        "Groundnut": 1.7,
        "Millet": 1.6,
    }
    base = tons_per_acre.get(crop_name, 2.2)
    moisture_factor = 1.05 if 40 <= assessment.soil_moisture <= 75 else 0.92
    ph_factor = 1.04 if 5.8 <= assessment.soil_ph <= 7.5 else 0.9
    climate_factor = 1.03 if 20 <= assessment.temperature_c <= 31 else 0.95
    predicted = base * assessment.area_acres * moisture_factor * ph_factor * climate_factor
    return round(predicted, 2)


def predict_yield_for_assessment(assessment, crop_name):
    bundle = _load_model_bundle()
    if bundle:
        input_frame = pd.DataFrame(
            [
                {
                    "location": assessment.location,
                    "season": assessment.season,
                    "crop_name": crop_name,
                    "area_acres": assessment.area_acres,
                    "soil_ph": assessment.soil_ph,
                    "rainfall_mm": assessment.rainfall_mm,
                    "avg_temperature_c": assessment.temperature_c,
                    "humidity": assessment.humidity,
                }
            ]
        )
        predicted = float(bundle["pipeline"].predict(input_frame)[0])
        explanation = (
            f"Prediction generated using a RandomForestRegressor model trained on "
            f"{bundle['records']} historical crop records."
        )
        return {
            "predicted_yield_tons": round(max(predicted, 0.1), 2),
            "model_name": "RandomForestRegressor",
            "model_version": bundle["version"],
            "explanation": explanation,
        }

    predicted = _heuristic_yield(assessment, crop_name)
    return {
        "predicted_yield_tons": predicted,
        "model_name": "Heuristic Baseline",
        "model_version": "fallback",
        "explanation": "A fallback estimate was used because no trained yield model was available yet.",
    }
