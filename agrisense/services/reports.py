from django.db.models import Avg, Count, Sum

from agrisense.models import CropHistory, FarmAssessment, SoilProfile, WeatherHistory


def build_dashboard_metrics():
    return {
        "soil_profiles": SoilProfile.objects.count(),
        "weather_records": WeatherHistory.objects.count(),
        "crop_history_records": CropHistory.objects.count(),
        "assessments": FarmAssessment.objects.count(),
    }


def build_report_data():
    yearly_rows = list(
        CropHistory.objects.values("year")
        .annotate(
            avg_yield=Avg("yield_tons"),
            total_area=Sum("area_acres"),
            record_count=Count("id"),
        )
        .order_by("year")
    )
    crop_rows = list(
        CropHistory.objects.values("crop_name")
        .annotate(
            avg_yield=Avg("yield_tons"),
            record_count=Count("id"),
        )
        .order_by("-avg_yield")
    )

    return {
        "yearly_performance": [
            {
                "year": row["year"],
                "avg_yield": round(float(row["avg_yield"] or 0), 2),
                "total_area": round(float(row["total_area"] or 0), 2),
                "record_count": int(row["record_count"]),
            }
            for row in yearly_rows
        ],
        "crop_comparison": [
            {
                "crop_name": row["crop_name"],
                "avg_yield": round(float(row["avg_yield"] or 0), 2),
                "record_count": int(row["record_count"]),
            }
            for row in crop_rows
        ],
    }


def build_assessment_summary(assessment):
    return (
        f"{assessment.farmer_name} in {assessment.location} ({assessment.season}) received "
        f"{assessment.crop_recommendation.recommended_crop} as the top crop recommendation with "
        f"an estimated yield of {assessment.yield_prediction.predicted_yield_tons} tons."
    )
