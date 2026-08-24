from django.db import models
from django.utils import timezone


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoilProfile(TimestampMixin):
    location = models.CharField(max_length=120, db_index=True)
    season = models.CharField(max_length=50, db_index=True)
    soil_type = models.CharField(max_length=80)
    ph = models.FloatField()
    moisture = models.FloatField()
    nitrogen = models.FloatField()
    phosphorus = models.FloatField()
    potassium = models.FloatField()
    organic_matter = models.FloatField()
    source = models.CharField(max_length=80, default="demo_csv")
    collected_on = models.DateField()


class WeatherHistory(TimestampMixin):
    location = models.CharField(max_length=120, db_index=True)
    season = models.CharField(max_length=50, db_index=True)
    year = models.IntegerField(db_index=True)
    month = models.CharField(max_length=20)
    avg_temperature_c = models.FloatField()
    rainfall_mm = models.FloatField()
    humidity = models.FloatField()
    source = models.CharField(max_length=80, default="demo_csv")


class CropHistory(TimestampMixin):
    location = models.CharField(max_length=120, db_index=True)
    season = models.CharField(max_length=50, db_index=True)
    year = models.IntegerField(db_index=True)
    crop_name = models.CharField(max_length=80, db_index=True)
    area_acres = models.FloatField()
    yield_tons = models.FloatField()
    soil_ph = models.FloatField()
    rainfall_mm = models.FloatField()
    avg_temperature_c = models.FloatField()
    humidity = models.FloatField()
    notes = models.TextField(blank=True, null=True)


class FarmAssessment(TimestampMixin):
    farmer_name = models.CharField(max_length=120)
    location = models.CharField(max_length=120, db_index=True)
    season = models.CharField(max_length=50, db_index=True)
    area_acres = models.FloatField()
    sowing_date = models.DateField()
    preferred_crop = models.CharField(max_length=80, blank=True, null=True)
    soil_ph = models.FloatField()
    soil_moisture = models.FloatField()
    nitrogen = models.FloatField()
    phosphorus = models.FloatField()
    potassium = models.FloatField()
    temperature_c = models.FloatField()
    rainfall_mm = models.FloatField()
    humidity = models.FloatField()
    status = models.CharField(max_length=50, default="completed")


class CropRecommendation(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="crop_recommendation",
    )
    recommended_crop = models.CharField(max_length=80)
    confidence_score = models.FloatField()
    rationale = models.TextField()
    alternative_crops = models.CharField(max_length=255, blank=True, null=True)


class FertilizerPlan(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="fertilizer_plan",
    )
    fertilizer_type = models.CharField(max_length=120)
    quantity_kg_per_acre = models.FloatField()
    application_schedule = models.TextField()
    notes = models.TextField(blank=True, null=True)


class PestRisk(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="pest_risk",
    )
    risk_level = models.CharField(max_length=50)
    probability = models.FloatField()
    high_risk_window = models.CharField(max_length=120)
    recommendations = models.TextField()


class YieldPrediction(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="yield_prediction",
    )
    predicted_yield_tons = models.FloatField()
    model_name = models.CharField(max_length=120)
    model_version = models.CharField(max_length=50)
    explanation = models.TextField()


class HarvestPlan(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="harvest_plan",
    )
    recommended_start_date = models.DateField()
    recommended_end_date = models.DateField()
    notes = models.TextField()


class ReportSnapshot(TimestampMixin):
    assessment = models.OneToOneField(
        FarmAssessment,
        on_delete=models.CASCADE,
        related_name="report_snapshot",
    )
    summary = models.TextField()
