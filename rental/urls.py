from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-logout/", views.admin_logout, name="admin_logout"),

    path("dashboard/", views.dashboard, name="dashboard"),

    path("vehicles/", views.vehicle_list, name="vehicle_list"),
    path("vehicles/add/", views.add_vehicle, name="add_vehicle"),

    path("customers/", views.customer_list, name="customer_list"),
    path("customers/add/", views.add_customer, name="add_customer"),

    path("reservations/", views.reservation_list, name="reservation_list"),
    path("reservations/add/", views.add_reservation, name="add_reservation"),

    path("insurance/", views.insurance_list, name="insurance_list"),
    path("insurance/add/", views.add_insurance, name="add_insurance"),

    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    path("terms/", views.terms, name="terms"),
]
from django.urls import path
from . import views

urlpatterns = [
    path("", views.admin_login, name="home"),

    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-logout/", views.admin_logout, name="admin_logout"),

    path("dashboard/", views.dashboard, name="dashboard"),

    # Admin Panel
    path("admin-panel/", views.admin_panel, name="admin_panel"),

    # My Portal
    path("my-portal/", views.my_portal, name="my_portal"),

    # Vehicles
    path("vehicles/", views.vehicle_list, name="vehicle_list"),
    path("vehicles/add/", views.add_vehicle, name="add_vehicle"),

    # Customers
    path("customers/", views.customer_list, name="customer_list"),
    path("customers/add/", views.add_customer, name="add_customer"),
    path(
        "customers/edit/<int:customer_id>/",
        views.edit_customer,
        name="edit_customer"
    ),
    path(
        "customers/delete/<int:customer_id>/",
        views.delete_customer,
        name="delete_customer"
    ),

    # Reservations
    path("reservations/", views.reservation_list, name="reservation_list"),
    path("reservations/add/", views.add_reservation, name="add_reservation"),

    # Insurance
    path("insurance/", views.insurance_list, name="insurance_list"),
    path("insurance/add/", views.add_insurance, name="add_insurance"),

    # Other pages
    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    path("terms/", views.terms, name="terms"),
]
path("my-portal/", views.my_portal, name="my_portal"),
