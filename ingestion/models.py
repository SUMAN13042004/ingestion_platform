from django.db import models


class IngestionJob(models.Model):
    dataset_name = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default="PENDING")

    total_rows = models.IntegerField(null=True, blank=True)
    processed_rows = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def progress(self):
        if self.total_rows:
            return (self.processed_rows / self.total_rows) * 100
        return 0

    def __str__(self):
        return f"{self.dataset_name} ({self.status})"


class IngestionLog(models.Model):
    job = models.ForeignKey(IngestionJob, on_delete=models.CASCADE)
    stage = models.CharField(max_length=100)
    message = models.TextField()

    table_name = models.CharField(max_length=255, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.stage} - {self.message[:50]}"