from django.db.models import Avg, Count

from agrisense.models import WeatherHistory


def analyze_weather_trends(location, season):
    rows = WeatherHistory.objects.filter(location=location, season=season).aggregate(
        avg_temperature_c=Avg("avg_temperature_c"),
        rainfall_mm=Avg("rainfall_mm"),
        humidity=Avg("humidity"),
        sample_size=Count("id"),
    )

    if rows["sample_size"] == 0:
        rows = WeatherHistory.objects.filter(season=season).aggregate(
            avg_temperature_c=Avg("avg_temperature_c"),
            rainfall_mm=Avg("rainfall_mm"),
            humidity=Avg("humidity"),
            sample_size=Count("id"),
        )

    avg_temp = round(float(rows["avg_temperature_c"] or 0), 1)
    rainfall = round(float(rows["rainfall_mm"] or 0), 1)
    humidity = round(float(rows["humidity"] or 0), 1)
    sample_size = int(rows["sample_size"] or 0)

    rainfall_note = "balanced rainfall"
    if rainfall >= 700:
        rainfall_note = "heavy rainfall support"
    elif rainfall <= 200:
        rainfall_note = "dry-weather pattern"

    temp_note = "moderate temperatures"
    if avg_temp >= 30:
        temp_note = "warmer-than-average temperatures"
    elif avg_temp <= 20:
        temp_note = "cool-season temperatures"

    summary = (
        f"{location} {season} history shows {temp_note}, {rainfall_note}, "
        f"and average humidity near {humidity}% based on {sample_size} historical observations."
    )

    return {
        "avg_temperature_c": avg_temp,
        "rainfall_mm": rainfall,
        "humidity": humidity,
        "sample_size": sample_size,
        "summary": summary,
    }
