from django.test import TestCase
from django.urls import reverse

from agrisense.models import FarmAssessment
from agrisense.services.preprocessing import preprocess_assessment_input


class PreprocessingTests(TestCase):
    def test_preprocess_assessment_input_normalizes_fields(self):
        payload = preprocess_assessment_input(
            {
                "farmer_name": "ravi kumar",
                "location": "warangal",
                "season": "kharif",
                "area_acres": "4",
                "sowing_date": "2026-06-20",
                "preferred_crop": "cotton",
                "soil_ph": "6.8",
                "soil_moisture": "62",
                "nitrogen": "46",
                "phosphorus": "30",
                "potassium": "44",
                "temperature_c": "29",
                "rainfall_mm": "760",
                "humidity": "79",
            }
        )

        self.assertEqual(payload["farmer_name"], "Ravi Kumar")
        self.assertEqual(payload["location"], "Warangal")
        self.assertEqual(payload["season"], "Kharif")
        self.assertEqual(payload["preferred_crop"], "Cotton")


class AssessmentViewTests(TestCase):
    def test_assessment_submission_creates_outputs(self):
        response = self.client.post(
            reverse("new_assessment"),
            data={
                "farmer_name": "Test Farmer",
                "location": "Pune",
                "season": "kharif",
                "area_acres": "3.2",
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
            },
            follow=False,
        )

        self.assertEqual(response.status_code, 302)
        assessment = FarmAssessment.objects.get()
        self.assertIsNotNone(assessment.crop_recommendation)
        self.assertIsNotNone(assessment.fertilizer_plan)
        self.assertIsNotNone(assessment.pest_risk)
        self.assertIsNotNone(assessment.yield_prediction)
        self.assertIsNotNone(assessment.harvest_plan)
        self.assertIsNotNone(assessment.report_snapshot)
