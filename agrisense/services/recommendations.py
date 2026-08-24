CROP_PROFILES = {
    "Rice": {
        "seasons": {"Kharif"},
        "ph": (5.5, 7.0),
        "moisture": (60, 95),
        "temperature": (24, 32),
        "rainfall": (700, 2000),
        "nutrient_need": {"nitrogen": 45, "phosphorus": 30, "potassium": 35},
    },
    "Wheat": {
        "seasons": {"Rabi"},
        "ph": (6.0, 7.5),
        "moisture": (35, 65),
        "temperature": (15, 25),
        "rainfall": (80, 300),
        "nutrient_need": {"nitrogen": 50, "phosphorus": 28, "potassium": 30},
    },
    "Maize": {
        "seasons": {"Kharif", "Rabi", "Summer"},
        "ph": (5.8, 7.5),
        "moisture": (45, 75),
        "temperature": (20, 30),
        "rainfall": (350, 900),
        "nutrient_need": {"nitrogen": 55, "phosphorus": 28, "potassium": 32},
    },
    "Cotton": {
        "seasons": {"Kharif", "Summer"},
        "ph": (6.0, 8.0),
        "moisture": (35, 65),
        "temperature": (23, 33),
        "rainfall": (400, 900),
        "nutrient_need": {"nitrogen": 45, "phosphorus": 25, "potassium": 40},
    },
    "Groundnut": {
        "seasons": {"Kharif", "Summer"},
        "ph": (6.0, 7.5),
        "moisture": (35, 60),
        "temperature": (22, 30),
        "rainfall": (350, 700),
        "nutrient_need": {"nitrogen": 25, "phosphorus": 30, "potassium": 28},
    },
    "Millet": {
        "seasons": {"Kharif", "Rabi"},
        "ph": (5.0, 7.8),
        "moisture": (25, 55),
        "temperature": (24, 34),
        "rainfall": (250, 600),
        "nutrient_need": {"nitrogen": 22, "phosphorus": 18, "potassium": 20},
    },
}


def _band_score(value, low, high, tolerance):
    if low <= value <= high:
        return 1.0
    if value < low:
        gap = low - value
    else:
        gap = value - high
    score = max(0.0, 1.0 - (gap / tolerance))
    return round(score, 3)


def _nutrient_score(actual, target):
    if actual >= target:
        return 1.0
    return max(0.2, round(actual / target, 3))


def generate_crop_recommendation(assessment, weather_trend):
    effective_rainfall = (
        (assessment.rainfall_mm + weather_trend["rainfall_mm"]) / 2
        if weather_trend["sample_size"]
        else assessment.rainfall_mm
    )
    effective_temp = (
        (assessment.temperature_c + weather_trend["avg_temperature_c"]) / 2
        if weather_trend["sample_size"]
        else assessment.temperature_c
    )

    scored = []
    for crop_name, profile in CROP_PROFILES.items():
        score = 0.0
        score += _band_score(assessment.soil_ph, *profile["ph"], tolerance=1.6) * 0.25
        score += _band_score(assessment.soil_moisture, *profile["moisture"], tolerance=30) * 0.2
        score += _band_score(effective_temp, *profile["temperature"], tolerance=10) * 0.2
        score += _band_score(effective_rainfall, *profile["rainfall"], tolerance=600) * 0.2

        nutrient_need = profile["nutrient_need"]
        nutrient_avg = (
            _nutrient_score(assessment.nitrogen, nutrient_need["nitrogen"])
            + _nutrient_score(assessment.phosphorus, nutrient_need["phosphorus"])
            + _nutrient_score(assessment.potassium, nutrient_need["potassium"])
        ) / 3
        score += nutrient_avg * 0.1

        if assessment.season in profile["seasons"]:
            score += 0.05
        if assessment.preferred_crop and assessment.preferred_crop == crop_name:
            score += 0.03

        scored.append((crop_name, round(score, 3)))

    scored.sort(key=lambda item: item[1], reverse=True)
    best_crop, best_score = scored[0]
    alternatives = [name for name, _score in scored[1:3]]
    confidence = min(99.0, round(best_score * 100, 1))

    rationale_parts = [
        f"Soil pH {assessment.soil_ph} and moisture {assessment.soil_moisture}% align best with {best_crop}.",
        f"Effective weather signals suggest about {round(effective_temp, 1)} C and {round(effective_rainfall, 1)} mm rainfall.",
        f"Nutrient availability N:{assessment.nitrogen}, P:{assessment.phosphorus}, K:{assessment.potassium} supports this crop better than the alternatives.",
    ]
    if alternatives:
        rationale_parts.append(f"Strong fallback options are {', '.join(alternatives)}.")

    return {
        "recommended_crop": best_crop,
        "confidence_score": confidence,
        "rationale": " ".join(rationale_parts),
        "alternative_crops": ", ".join(alternatives),
    }
