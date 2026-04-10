from django.urls import path
from .api import UniversalIngestView, ProgressView, LogsView, JobDetailView

urlpatterns = [
    path("ingest/", UniversalIngestView.as_view()),
    path("progress/<int:job_id>/", ProgressView.as_view()),
    path("logs/<int:job_id>/", LogsView.as_view()),
    path("job/<int:job_id>/", JobDetailView.as_view()),
]