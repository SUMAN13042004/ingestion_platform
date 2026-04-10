import os
import django

# 🔥 SET DJANGO SETTINGS
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from tenants.models import Client, Domain


def create_tenant(
    schema_name,
    domain,
    name,
    company_name="Default Company",
    product_name="Ingestion Platform",
):
    """
    Create a new tenant with domain
    """

    # =========================
    # 🔒 SANITIZE INPUT
    # =========================
    schema_name = schema_name.lower().replace(" ", "_")
    domain = domain.lower()

    # =========================
    # 🔍 CHECK EXISTING TENANT
    # =========================
    if Client.objects.filter(schema_name=schema_name).exists():
        print(f"❌ Tenant with schema '{schema_name}' already exists")
        return

    # =========================
    # 🔍 CHECK EXISTING DOMAIN
    # =========================
    if Domain.objects.filter(domain=domain).exists():
        print(f"❌ Domain '{domain}' already exists")
        return

    # =========================
    # 🚀 CREATE TENANT
    # =========================
    tenant = Client(
        schema_name=schema_name,
        name=name,
        company_name=company_name,
        product_name=product_name,
    )

    tenant.save()  # 🔥 This creates schema automatically

    # =========================
    # 🌐 ASSIGN DOMAIN
    # =========================
    Domain.objects.create(
        domain=domain,
        tenant=tenant,
        is_primary=True,
    )

    print("\n✅ Tenant Created Successfully!")
    print(f"Schema: {tenant.schema_name}")
    print(f"Domain: {domain}")
    print(f"API Key: {tenant.api_key}")
    print("")


# =========================
# 🔥 CLI ENTRY
# =========================

if __name__ == "__main__":

    print("\n--- Create New Tenant ---")

    schema_name = input("Enter schema name (e.g. client1): ").strip()
    domain = input("Enter domain (e.g. client1.localhost): ").strip()
    name = input("Enter tenant name: ").strip()

    company_name = input("Enter company name (optional): ").strip() or "Default Company"
    product_name = input("Enter product name (optional): ").strip() or "Ingestion Platform"

    create_tenant(
        schema_name=schema_name,
        domain=domain,
        name=name,
        company_name=company_name,
        product_name=product_name,
    )