from django.contrib import admin
from .models import (
    Customer,
    Vehicle,
    Reservation,
    FleetInspection,
    InsurancePolicy,
    InsuranceAudit,
    Invoice,
    Payment,
)

models_to_register = [
    Customer,
    Vehicle,
    Reservation,
    FleetInspection,
    InsurancePolicy,
    InsuranceAudit,
    Invoice,
    Payment,
]

for model in models_to_register:
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass