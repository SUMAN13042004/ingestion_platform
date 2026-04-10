from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from django.conf import settings

from .models import IngestionJob, IngestionLog
from .tasks import run_ingestion

import tempfile
import requests
import os


# =========================
# 🔷 1. UNIVERSAL INGEST API
# =========================

class UniversalIngestView(APIView):

    def post(self, request):

        file = request.FILES.get("file")
        url = request.data.get("url")

        if not file and not url:
            return Response(
                {"error": "Provide either file or URL"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # =========================
            # 🔥 CREATE JOB
            # =========================
            job = IngestionJob.objects.create(
                dataset_name=file.name if file else "url_dataset",
                status="PENDING",
                processed_rows=0
            )

            file_path = None
            file_name = None

            # =========================
            # 🔥 FILE INGESTION
            # =========================
            if file:
                temp = tempfile.NamedTemporaryFile(delete=False)

                for chunk in file.chunks():
                    temp.write(chunk)

                temp.close()

                file_path = temp.name
                file_name = file.name

            # =========================
            # 🔥 URL INGESTION (STREAMED)
            # =========================
            elif url:
                response = requests.get(url, stream=True, timeout=30)

                if response.status_code != 200:
                    return Response(
                        {"error": "Failed to fetch URL"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                content_type = response.headers.get("Content-Type", "")

                # 🔥 Smart filename handling
                file_name = os.path.basename(url)

                if not file_name or "." not in file_name:
                    if "json" in content_type:
                        file_name = "data.json"
                    elif "csv" in content_type:
                        file_name = "data.csv"
                    elif "excel" in content_type or "spreadsheet" in content_type:
                        file_name = "data.xlsx"
                    else:
                        file_name = "data.json"

                temp = tempfile.NamedTemporaryFile(delete=False)

                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temp.write(chunk)

                temp.close()

                file_path = temp.name

            # =========================
            # 🔥 TRIGGER ASYNC INGESTION
            # =========================
            run_ingestion.delay(
                job.id,
                request.tenant.schema_name,
                file_path,
                file_name
            )

            return Response({
                "job_id": job.id,
                "status": "started"
            })

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# =========================
# 🔷 2. PROGRESS API
# =========================

class ProgressView(APIView):

    def get(self, request, job_id):

        try:
            job = IngestionJob.objects.get(id=job_id)
        except IngestionJob.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        progress_percent = 0
        if hasattr(job, "total_rows") and job.total_rows:
            progress_percent = (job.processed_rows / job.total_rows) * 100

        return Response({
            "job_id": job.id,
            "status": job.status,
            "total_rows": getattr(job, "total_rows", None),
            "processed_rows": job.processed_rows,
            "progress_percent": round(progress_percent, 2)
        })


# =========================
# 🔷 3. LOGS API
# =========================

class LogsView(APIView):

    def get(self, request, job_id):

        logs = IngestionLog.objects.filter(job_id=job_id).order_by("created_at")

        return Response([
            {
                "stage": log.stage,
                "message": log.message,
                "table_name": log.table_name,
                "time": log.created_at
            }
            for log in logs
        ])


# =========================
# 🔷 4. JOB DETAIL API
# =========================

class JobDetailView(APIView):

    def get(self, request, job_id):

        try:
            job = IngestionJob.objects.get(id=job_id)
        except IngestionJob.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        progress_percent = 0
        if hasattr(job, "total_rows") and job.total_rows:
            progress_percent = (job.processed_rows / job.total_rows) * 100

        return Response({
            "id": job.id,
            "dataset": job.dataset_name,
            "status": job.status,
            "processed_rows": job.processed_rows,
            "progress_percent": round(progress_percent, 2),
            "created_at": job.created_at
        })