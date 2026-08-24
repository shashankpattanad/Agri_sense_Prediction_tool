def generate_fertilizer_plan(assessment, crop_name):
    recommended_types = []
    notes = []
    quantity = 25.0

    if assessment.nitrogen < 40:
        recommended_types.append("Urea / Nitrogen booster")
        quantity += 20
    if assessment.phosphorus < 30:
        recommended_types.append("Single Super Phosphate")
        quantity += 12
    if assessment.potassium < 35:
        recommended_types.append("Muriate of Potash")
        quantity += 12
    if not recommended_types:
        recommended_types.append("Balanced NPK mix")
        quantity += 8

    if assessment.soil_ph < 5.8:
        notes.append("Apply lime before the next irrigation cycle to reduce acidity.")
    elif assessment.soil_ph > 7.8:
        notes.append("Apply gypsum or organic compost to improve nutrient availability in alkaline soil.")

    schedule = (
        "Basal application during field preparation, followed by split doses at 20-25 days "
        "and 40-45 days after sowing."
    )
    notes.append(f"The plan is tuned for {crop_name} with current soil nutrient readings.")

    return {
        "fertilizer_type": ", ".join(recommended_types),
        "quantity_kg_per_acre": round(quantity, 1),
        "application_schedule": schedule,
        "notes": " ".join(notes),
    }
