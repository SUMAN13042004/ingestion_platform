from celery import shared_task
from django.db import connection
from django_tenants.utils import schema_context

from .models import IngestionJob, IngestionLog
from .services.parser import parse_file
from .services.detector import detect
from .services.normalizer import Normalizer
from .services.schema_engine import create_or_update_table
from .services.inserter import bulk_insert
from .services.type_inference import infer_dataframe_types

import os


@shared_task(bind=True)
def run_ingestion(self, job_id, schema_name, file_path, file_name):

    with schema_context(schema_name):

        job = IngestionJob.objects.get(id=job_id)
        job.status = "PROCESSING"
        job.processed_rows = 0
        job.save()

        normalizer = Normalizer()

        try:
            file_type = detect(file_name, None)

            with open(file_path, "rb") as f:

                tables = parse_file(f, file_type)

                for table_name, df in tables.items():

                    if df is None or df.empty:
                        continue

                    df = normalizer.normalize(df)

                    inferred = infer_dataframe_types(df)

                    with connection.cursor() as cursor:
                        create_or_update_table(cursor, table_name, df, inferred)
                        bulk_insert(cursor, table_name, df)

                    job.processed_rows += len(df)

                    IngestionLog.objects.create(
                        job=job,
                        stage="TABLE_INGESTED",
                        table_name=table_name,
                        message=f"{len(df)} rows inserted"
                    )

                job.save(update_fields=["processed_rows"])
                        
            job.status = "SUCCESS"

        except Exception as e:
            job.status = "FAILED"

            IngestionLog.objects.create(
                job=job,
                stage="ERROR",
                message=str(e)
            )

            raise e

        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

            job.save()