from datetime import timedelta


CROP_DURATION_DAYS = {
    "Rice": 125,
    "Wheat": 120,
    "Maize": 105,
    "Cotton": 165,
    "Groundnut": 115,
    "Millet": 95,
}


def build_harvest_plan(assessment, crop_name, pest_risk_level):
    crop_duration = CROP_DURATION_DAYS.get(crop_name, 110)
    start_date = assessment.sowing_date + timedelta(days=crop_duration)
    end_date = start_date + timedelta(days=10)

    notes = [f"Estimated crop duration for {crop_name} is about {crop_duration} days."]
    if pest_risk_level == "High":
        notes.append("Increase pre-harvest field inspections because pest pressure is elevated.")
    if assessment.rainfall_mm > 700:
        notes.append("Keep drying and storage arrangements ready because post-harvest moisture risk is higher.")

    return {
        "recommended_start_date": start_date,
        "recommended_end_date": end_date,
        "notes": " ".join(notes),
    }
