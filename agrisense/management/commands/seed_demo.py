from pathlib import Path

import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from agrisense.models import (
    CropHistory,
    CropRecommendation,
    FarmAssessment,
    FertilizerPlan,
    HarvestPlan,
    PestRisk,
    ReportSnapshot,
    SoilProfile,
    WeatherHistory,
    YieldPrediction,
)
from agrisense.services.preprocessing import preprocess_assessment_input
from agrisense.services.workflow import run_assessment_workflow


def _data_file(name):
    return Path(settings.SAMPLE_DATA_DIR) / name


class Command(BaseCommand):
    help = "Load demo soil, weather, crop, and assessment data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Clear existing tables before loading demo data.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            self._reset_tables()

        soil_count = self._load_soil_profiles()
        weather_count = self._load_weather_history()
        crop_count = self._load_crop_history()
        assessment = self._seed_demo_assessment()

        self.stdout.write(
            self.style.SUCCESS(
                "Seed complete: "
                f"{soil_count} soil profiles, "
                f"{weather_count} weather rows, "
                f"{crop_count} crop history rows loaded."
            )
        )
        if assessment:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Created demo assessment #{assessment.id} for {assessment.farmer_name}."
                )
            )

    def _reset_tables(self):
        for model in [
            ReportSnapshot,
            HarvestPlan,
            YieldPrediction,
            PestRisk,
            FertilizerPlan,
            CropRecommendation,
            FarmAssessment,
            CropHistory,
            WeatherHistory,
            SoilProfile,
        ]:
            model.objects.all().delete()

    def _load_soil_profiles(self):
        if SoilProfile.objects.exists():
            return 0

        frame = pd.read_csv(_data_file("soil_profiles.csv"), parse_dates=["collected_on"])
        records = [
            SoilProfile(
                location=row.location,
                season=row.season,
                soil_type=row.soil_type,
                ph=float(row.ph),
                moisture=float(row.moisture),
                nitrogen=float(row.nitrogen),
                phosphorus=float(row.phosphorus),
                potassium=float(row.potassium),
                organic_matter=float(row.organic_matter),
                source=row.source,
                collected_on=row.collected_on.date(),
            )
            for row in frame.itertuples(index=False)
        ]
        SoilProfile.objects.bulk_create(records)
        return len(records)

    def _load_weather_history(self):
        if WeatherHistory.objects.exists():
            return 0

        frame = pd.read_csv(_data_file("weather_history.csv"))
        records = [
            WeatherHistory(
                location=row.location,
                season=row.season,
                year=int(row.year),
                month=row.month,
                avg_temperature_c=float(row.avg_temperature_c),
                rainfall_mm=float(row.rainfall_mm),
                humidity=float(row.humidity),
                source=row.source,
            )
            for row in frame.itertuples(index=False)
        ]
        WeatherHistory.objects.bulk_create(records)
        return len(records)

    def _load_crop_history(self):
        if CropHistory.objects.exists():
            return 0

        frame = pd.read_csv(_data_file("crop_history.csv"))
        records = [
            CropHistory(
                location=row.location,
                season=row.season,
                year=int(row.year),
                crop_name=row.crop_name,
                area_acres=float(row.area_acres),
                yield_tons=float(row.yield_tons),
                soil_ph=float(row.soil_ph),
                rainfall_mm=float(row.rainfall_mm),
                avg_temperature_c=float(row.avg_temperature_c),
                humidity=float(row.humidity),
                notes=row.notes,
            )
            for row in frame.itertuples(index=False)
        ]
        CropHistory.objects.bulk_create(records)
        return len(records)

    def _seed_demo_assessment(self):
        if FarmAssessment.objects.filter(farmer_name="Demo Farmer", location="Pune").exists():
            return None

        payload = preprocess_assessment_input(
            {
                "farmer_name": "Demo Farmer",
                "location": "Pune",
                "season": "Kharif",
                "area_acres": "3.5",
                "sowing_date": "2026-06-18",
                "preferred_crop": "Rice",
                "soil_ph": "6.4",
                "soil_moisture": "68",
                "nitrogen": "54",
                "phosphorus": "36",
                "potassium": "42",
                "temperature_c": "28",
                "rainfall_mm": "820",
                "humidity": "81",
            }
        )

        with transaction.atomic():
            assessment = FarmAssessment.objects.create(**payload)
            run_assessment_workflow(assessment)
        return assessment
