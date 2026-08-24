def assess_pest_risk(assessment, crop_name):
    risk_score = 0.15
    recommendations = []

    if assessment.humidity >= 80:
        risk_score += 0.3
        recommendations.append("Increase field scouting because high humidity supports fungal spread.")
    if assessment.rainfall_mm >= 700:
        risk_score += 0.2
        recommendations.append("Check standing water and drainage to reduce disease pressure.")
    if 24 <= assessment.temperature_c <= 32:
        risk_score += 0.15
    if crop_name in {"Rice", "Cotton"}:
        risk_score += 0.1
        recommendations.append(f"Monitor {crop_name.lower()} plots for insect damage twice each week.")
    if assessment.soil_moisture >= 75:
        risk_score += 0.1
        recommendations.append("Avoid over-irrigation to reduce pest-friendly field conditions.")

    probability = min(95.0, round(risk_score * 100, 1))
    if probability >= 70:
        risk_level = "High"
        window = "Next 7-10 days"
    elif probability >= 45:
        risk_level = "Moderate"
        window = "Next 10-14 days"
    else:
        risk_level = "Low"
        window = "Routine weekly monitoring"

    if not recommendations:
        recommendations.append("Continue routine inspection and maintain clean field boundaries.")

    return {
        "risk_level": risk_level,
        "probability": probability,
        "high_risk_window": window,
        "recommendations": " ".join(recommendations),
    }
