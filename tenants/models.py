from django_tenants.models import TenantMixin, DomainMixin
from django.db import models
import uuid
import re


class Client(TenantMixin):
    name = models.CharField(max_length=100)
    company_name = models.CharField(max_length=255, default="")
    product_name = models.CharField(max_length=255)

    schema_name = models.CharField(max_length=50, unique=True, db_index=True)

    api_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, db_index=True)

    auto_create_schema = True

    def save(self, *args, **kwargs):
        # 🔒 Enforce safe schema naming (VERY IMPORTANT for dynamic SQL later)
        self.schema_name = re.sub(r'[^a-z0-9_]', '_', self.schema_name.lower())
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.company_name} - {self.name}"


class Domain(DomainMixin):
    pass