from agrisense.models import (
    CropRecommendation,
    FertilizerPlan,
    HarvestPlan,
    PestRisk,
    ReportSnapshot,
    YieldPrediction,
)
from agrisense.services.fertilizer import generate_fertilizer_plan
from agrisense.services.harvest import build_harvest_plan
from agrisense.services.pest import assess_pest_risk
from agrisense.services.recommendations import generate_crop_recommendation
from agrisense.services.reports import build_assessment_summary
from agrisense.services.weather import analyze_weather_trends
from agrisense.services.yield_prediction import predict_yield_for_assessment


def run_assessment_workflow(assessment):
    weather_summary = analyze_weather_trends(assessment.location, assessment.season)
    recommendation_data = generate_crop_recommendation(assessment, weather_summary)
    recommendation = CropRecommendation.objects.create(
        assessment=assessment,
        **recommendation_data,
    )

    fertilizer_data = generate_fertilizer_plan(
        assessment, recommendation.recommended_crop
    )
    fertilizer_plan = FertilizerPlan.objects.create(
        assessment=assessment,
        **fertilizer_data,
    )

    pest_data = assess_pest_risk(assessment, recommendation.recommended_crop)
    pest_risk = PestRisk.objects.create(assessment=assessment, **pest_data)

    yield_data = predict_yield_for_assessment(assessment, recommendation.recommended_crop)
    yield_prediction = YieldPrediction.objects.create(assessment=assessment, **yield_data)

    harvest_data = build_harvest_plan(
        assessment,
        recommendation.recommended_crop,
        pest_risk.risk_level,
    )
    harvest_plan = HarvestPlan.objects.create(assessment=assessment, **harvest_data)

    report_snapshot = ReportSnapshot.objects.create(
        assessment=assessment,
        summary=build_assessment_summary(assessment),
    )

    return {
        "weather_summary": weather_summary,
        "recommendation": recommendation,
        "fertilizer_plan": fertilizer_plan,
        "pest_risk": pest_risk,
        "yield_prediction": yield_prediction,
        "harvest_plan": harvest_plan,
        "report_snapshot": report_snapshot,
    }
