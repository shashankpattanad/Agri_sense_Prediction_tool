from datetime import datetime


class ValidationError(ValueError):
    """Raised when form input is incomplete or out of range."""


SEASONS = {
    "kharif": "Kharif",
    "rabi": "Rabi",
    "summer": "Summer",
}


def _require_text(data, field_name, label):
    value = str(data.get(field_name, "")).strip()
    if not value:
        raise ValidationError(f"{label} is required.")
    return value


def _parse_float(data, field_name, label, minimum=None, maximum=None):
    raw_value = data.get(field_name, "")
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{label} must be a valid number.") from exc

    if minimum is not None and value < minimum:
        raise ValidationError(f"{label} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise ValidationError(f"{label} must be at most {maximum}.")
    return round(value, 2)


def preprocess_assessment_input(data):
    farmer_name = _require_text(data, "farmer_name", "Farmer name").title()
    location = _require_text(data, "location", "Location").title()
    season_value = _require_text(data, "season", "Season").lower()
    season = SEASONS.get(season_value, season_value.title())

    sowing_date_raw = _require_text(data, "sowing_date", "Sowing date")
    try:
        sowing_date = datetime.strptime(sowing_date_raw, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValidationError("Sowing date must use YYYY-MM-DD format.") from exc

    preferred_crop = str(data.get("preferred_crop", "")).strip().title() or None

    return {
        "farmer_name": farmer_name,
        "location": location,
        "season": season,
        "area_acres": _parse_float(data, "area_acres", "Area", minimum=0.1, maximum=5000),
        "sowing_date": sowing_date,
        "preferred_crop": preferred_crop,
        "soil_ph": _parse_float(data, "soil_ph", "Soil pH", minimum=3.0, maximum=10.0),
        "soil_moisture": _parse_float(data, "soil_moisture", "Soil moisture", minimum=0, maximum=100),
        "nitrogen": _parse_float(data, "nitrogen", "Nitrogen", minimum=0, maximum=300),
        "phosphorus": _parse_float(data, "phosphorus", "Phosphorus", minimum=0, maximum=300),
        "potassium": _parse_float(data, "potassium", "Potassium", minimum=0, maximum=300),
        "temperature_c": _parse_float(data, "temperature_c", "Temperature", minimum=-10, maximum=60),
        "rainfall_mm": _parse_float(data, "rainfall_mm", "Rainfall", minimum=0, maximum=5000),
        "humidity": _parse_float(data, "humidity", "Humidity", minimum=0, maximum=100),
    }
