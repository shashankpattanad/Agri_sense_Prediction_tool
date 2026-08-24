from django.urls import path

from agrisense import views


urlpatterns = [
    path("", views.index, name="index"),
    path("assessment/new", views.new_assessment, name="new_assessment"),
    path("assessment/<int:assessment_id>", views.assessment_detail, name="assessment_detail"),
    path("reports", views.reports, name="reports"),
]
