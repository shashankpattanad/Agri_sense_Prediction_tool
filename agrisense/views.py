from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render

from agrisense.models import FarmAssessment
from agrisense.services.preprocessing import ValidationError, preprocess_assessment_input
from agrisense.services.reports import build_dashboard_metrics, build_report_data
from agrisense.services.weather import analyze_weather_trends
from agrisense.services.workflow import run_assessment_workflow


def index(request):
    metrics = build_dashboard_metrics()
    recent_assessments = FarmAssessment.objects.order_by("-created_at")[:5]
    return render(
        request,
        "index.html",
        {"metrics": metrics, "recent_assessments": recent_assessments},
    )


def new_assessment(request):
    form_data = request.POST.dict() if request.method == "POST" else {}
    if request.method == "POST":
        try:
            payload = preprocess_assessment_input(request.POST)
            with transaction.atomic():
                assessment = FarmAssessment.objects.create(**payload)
                run_assessment_workflow(assessment)
            messages.success(request, "Assessment completed successfully.")
            return redirect("assessment_detail", assessment_id=assessment.id)
        except ValidationError as exc:
            messages.error(request, str(exc))

    return render(request, "assessment_form.html", {"form_data": form_data})


def assessment_detail(request, assessment_id):
    try:
        assessment = FarmAssessment.objects.get(id=assessment_id)
    except FarmAssessment.DoesNotExist as exc:
        raise Http404("Assessment not found.") from exc

    weather_summary = analyze_weather_trends(assessment.location, assessment.season)
    return render(
        request,
        "assessment_detail.html",
        {"assessment": assessment, "weather_summary": weather_summary},
    )


def reports(request):
    metrics = build_dashboard_metrics()
    report_data = build_report_data()
    return render(
        request,
        "reports.html",
        {"metrics": metrics, "report_data": report_data},
    )
