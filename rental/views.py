from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Q
from django.db.models.deletion import ProtectedError
from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect
from django.db.models import Sum, Q
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth import logout
from django.contrib.auth.decorators import user_passes_test

from .models import (
    Vehicle,
    Customer,
    Reservation,
    Invoice,
    Payment,
    InsurancePolicy,
)


# Allow only active Django superusers
def admin_only(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_superuser
    )


# Protect all website pages
admin_required = user_passes_test(
    admin_only,
    login_url="/admin-login/",
    redirect_field_name="next",
)


# Home page
@admin_required
def home(request):
    return redirect("dashboard")


# Admin login page
def admin_login(request):
    if request.user.is_authenticated and admin_only(request.user):
        return redirect("dashboard")

    if request.method == "POST":
        from django.contrib.auth import authenticate, login

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and admin_only(user):
            login(request, user)

            next_url = request.POST.get("next", "")

            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)

            return redirect("dashboard")

        messages.error(
            request,
            "Invalid credentials. Only the active Superuser can log in."
        )

    return render(
        request,
        "rental/admin_login.html",
        {"next": request.GET.get("next", "")}
    )


# Admin logout
@admin_required
def admin_logout(request):
    logout(request)
    return redirect("admin_login")


# Dashboard
@admin_required
def dashboard(request):
    context = {
        "total_vehicles": Vehicle.objects.count(),

        "available_vehicles": Vehicle.objects.filter(
            status="AVAILABLE"
        ).count(),

        "rented_vehicles": Vehicle.objects.filter(
            status="RENTED"
        ).count(),

        "maintenance_vehicles": Vehicle.objects.filter(
            status="MAINTENANCE"
        ).count(),

        "total_customers": Customer.objects.count(),

        "total_reservations": Reservation.objects.count(),

        "pending_reservations": Reservation.objects.filter(
            status="PENDING"
        ).count(),

        "confirmed_reservations": Reservation.objects.filter(
            status="CONFIRMED"
        ).count(),

        "active_reservations": Reservation.objects.filter(
            status="ACTIVE"
        ).count(),

        "completed_reservations": Reservation.objects.filter(
            status="COMPLETED"
        ).count(),

        "cancelled_reservations": Reservation.objects.filter(
            status="CANCELLED"
        ).count(),

        "total_insurance_policies": InsurancePolicy.objects.count(),

        "total_invoices": Invoice.objects.count(),

        "unpaid_invoices": Invoice.objects.filter(
            status__in=["UNPAID", "PARTIAL", "OVERDUE"]
        ).count(),

        "total_payments": (
            Payment.objects.aggregate(total=Sum("amount"))["total"]
            or Decimal("0.00")
        ),

        "recent_reservations": Reservation.objects.select_related(
            "customer", "vehicle"
        ).order_by("-id")[:5],
    }

    return render(request, "rental/dashboard.html", context)


# Vehicle list and filters
@admin_required
def vehicle_list(request):
    vehicles = Vehicle.objects.all().order_by(
        "brand", "model_name"
    )

    category = request.GET.get("category", "").strip()
    location = request.GET.get("location", "").strip()
    status = request.GET.get("status", "").strip()
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    search = request.GET.get("search", "").strip()

    valid_categories = {
        value for value, label in Vehicle.CATEGORY_CHOICES
    }

    valid_statuses = {
        value for value, label in Vehicle.STATUS_CHOICES
    }

    if category in valid_categories:
        vehicles = vehicles.filter(category=category)

    if location:
        vehicles = vehicles.filter(
            location__icontains=location
        )

    if status in valid_statuses:
        vehicles = vehicles.filter(status=status)

    if min_price:
        try:
            price = Decimal(min_price)
            if price >= 0:
                vehicles = vehicles.filter(
                    price_per_day__gte=price
                )
        except InvalidOperation:
            pass

    if max_price:
        try:
            price = Decimal(max_price)
            if price >= 0:
                vehicles = vehicles.filter(
                    price_per_day__lte=price
                )
        except InvalidOperation:
            pass

    if search:
        vehicles = vehicles.filter(
            Q(brand__icontains=search)
            | Q(model_name__icontains=search)
            | Q(registration_number__icontains=search)
        )

    context = {
        "vehicles": vehicles,
        "categories": Vehicle.CATEGORY_CHOICES,
        "statuses": Vehicle.STATUS_CHOICES,
        "selected_category": category,
        "selected_location": location,
        "selected_status": status,
        "selected_min_price": min_price,
        "selected_max_price": max_price,
        "selected_search": search,
    }

    return render(
        request,
        "rental/vehicle_list.html",
        context
    )


# Customer list
@admin_required
def customer_list(request):
    customers = Customer.objects.all().order_by("full_name")

    return render(
        request,
        "rental/customer_list.html",
        {"customers": customers}
    )


# Reservation list and filter
@admin_required
def reservation_list(request):
    reservations = Reservation.objects.select_related(
        "customer", "vehicle"
    ).all().order_by("-id")

    status = request.GET.get("status", "").strip()

    valid_statuses = {
        value for value, label in Reservation.STATUS_CHOICES
    }

    if status in valid_statuses:
        reservations = reservations.filter(status=status)

    return render(
        request,
        "rental/reservation_list.html",
        {
            "reservations": reservations,
            "selected_status": status,
        }
    )


# Insurance list
@admin_required
def insurance_list(request):
    policies = InsurancePolicy.objects.select_related(
        "vehicle"
    ).all().order_by("end_date")

    return render(
        request,
        "rental/insurance_list.html",
        {"policies": policies}
    )


# Add vehicle
@admin_required
def add_vehicle(request):
    if request.method == "POST":
        try:
            vehicle = Vehicle(
                registration_number=request.POST.get(
                    "registration_number", ""
                ).strip(),

                brand=request.POST.get("brand", "").strip(),

                model_name=request.POST.get(
                    "model_name", ""
                ).strip(),

                category=request.POST.get("category", ""),

                manufacturing_year=int(
                    request.POST.get("manufacturing_year", "")
                ),

                fuel_type=request.POST.get(
                    "fuel_type", ""
                ).strip(),

                transmission=request.POST.get(
                    "transmission", ""
                ).strip(),

                price_per_day=Decimal(
                    request.POST.get("price_per_day", "")
                ),

                status=request.POST.get(
                    "status", "AVAILABLE"
                ),

                location=request.POST.get(
                    "location", ""
                ).strip(),
            )

            vehicle.full_clean()
            vehicle.save()

            messages.success(
                request,
                "Vehicle added successfully!"
            )

            return redirect("dashboard")

        except (ValueError, InvalidOperation, ValidationError) as error:
            messages.error(
                request,
                f"Could not add vehicle: {error}"
            )

    return render(
        request,
        "rental/add_vehicle.html",
        {
            "categories": Vehicle.CATEGORY_CHOICES,
            "statuses": Vehicle.STATUS_CHOICES,
        }
    )


# Add customer
@admin_required
def add_customer(request):
    if request.method == "POST":
        try:
            customer = Customer(
                full_name=request.POST.get(
                    "full_name", ""
                ).strip(),

                email=request.POST.get(
                    "email", ""
                ).strip(),

                phone=request.POST.get(
                    "phone", ""
                ).strip(),

                driving_license_number=request.POST.get(
                    "driving_license_number", ""
                ).strip(),

                address=request.POST.get(
                    "address", ""
                ).strip(),

                location=request.POST.get(
                    "location", ""
                ).strip(),
            )

            if request.FILES.get("photo"):
                customer.photo = request.FILES["photo"]

            customer.full_clean()
            customer.save()

            messages.success(
                request,
                "Customer added successfully!"
            )

            return redirect("dashboard")

        except (ValueError, ValidationError) as error:
            messages.error(
                request,
                f"Could not add customer: {error}"
            )

    return render(
        request,
        "rental/add_customer.html"
    )


# Add reservation
@admin_required
def add_reservation(request):
    if request.method == "POST":
        try:
            reservation = Reservation(
                customer_id=request.POST.get("customer"),
                vehicle_id=request.POST.get("vehicle"),
                pickup_date=request.POST.get("pickup_date"),
                return_date=request.POST.get("return_date"),
                status=request.POST.get("status", "PENDING"),
            )

            reservation.full_clean()
            reservation.save()

            messages.success(
                request,
                "Booking added successfully!"
            )

            return redirect("dashboard")

        except (ValueError, ValidationError) as error:
            messages.error(
                request,
                f"Could not add booking: {error}"
            )

    return render(
        request,
        "rental/add_reservation.html",
        {
            "customers": Customer.objects.all().order_by("full_name"),

            "vehicles": Vehicle.objects.filter(
                status="AVAILABLE"
            ).order_by("brand", "model_name"),

            "statuses": Reservation.STATUS_CHOICES,
        }
    )


# Add insurance policy
@admin_required
def add_insurance(request):
    if request.method == "POST":
        try:
            policy = InsurancePolicy(
                vehicle_id=request.POST.get("vehicle"),

                provider=request.POST.get(
                    "provider", ""
                ).strip(),

                policy_number=request.POST.get(
                    "policy_number", ""
                ).strip(),

                start_date=request.POST.get("start_date"),

                end_date=request.POST.get("end_date"),

                coverage_amount=Decimal(
                    request.POST.get("coverage_amount", "")
                ),

                premium_amount=Decimal(
                    request.POST.get("premium_amount", "")
                ),
            )

            policy.full_clean()
            policy.save()

            messages.success(
                request,
                "Insurance policy added successfully!"
            )

            return redirect("dashboard")

        except (ValueError, InvalidOperation, ValidationError) as error:
            messages.error(
                request,
                f"Could not add insurance: {error}"
            )

    return render(
        request,
        "rental/add_insurance.html",
        {
            "vehicles": Vehicle.objects.all().order_by(
                "brand", "model_name"
            )
        }
    )


# Privacy policy
@admin_required
def privacy_policy(request):
    return render(
        request,
        "rental/privacy_policy.html"
    )


# Terms and conditions
@admin_required
def terms(request):
    return render(
        request,
        "rental/terms.html"
    )
# ADMIN PANEL
@admin_required
def admin_panel(request):
    context = {
        "total_customers": Customer.objects.count(),
        "total_vehicles": Vehicle.objects.count(),
        "total_reservations": Reservation.objects.count(),
        "total_insurance": InsurancePolicy.objects.count(),
    }

    return render(
        request,
        "rental/admin_panel.html",
        context
    )


# EDIT CUSTOMER DETAILS
@admin_required
def edit_customer(request, customer_id):
    customer = get_object_or_404(
        Customer,
        id=customer_id
    )

    if request.method == "POST":
        try:
            customer.full_name = request.POST.get(
                "full_name", ""
            ).strip()

            customer.email = request.POST.get(
                "email", ""
            ).strip()

            customer.phone = request.POST.get(
                "phone", ""
            ).strip()

            customer.driving_license_number = request.POST.get(
                "driving_license_number", ""
            ).strip()

            customer.address = request.POST.get(
                "address", ""
            ).strip()

            customer.location = request.POST.get(
                "location", ""
            ).strip()

            if request.FILES.get("photo"):
                customer.photo = request.FILES["photo"]

            customer.full_clean()
            customer.save()

            messages.success(
                request,
                "Customer details updated successfully!"
            )

            return redirect("customer_list")

        except ValidationError as error:
            messages.error(
                request,
                f"Could not update customer: {error}"
            )

    return render(
        request,
        "rental/edit_customer.html",
        {"customer": customer}
    )


# DELETE CUSTOMER
@admin_required
def delete_customer(request, customer_id):
    customer = get_object_or_404(
        Customer,
        id=customer_id
    )

    if request.method == "POST":
        try:
            customer.delete()

            messages.success(
                request,
                "Customer deleted successfully!"
            )

        except ProtectedError:
            messages.error(
                request,
                "This customer has existing bookings. "
                "You cannot delete this customer."
            )

    return redirect("customer_list")


# MY PORTAL - ALL BOOKINGS AND CUSTOMER DETAILS
@admin_required
def my_portal(request):
    reservations = (
        Reservation.objects
        .select_related("customer", "vehicle")
        .prefetch_related("invoice_set__payments")
        .order_by("-id")
    )

    status = request.GET.get("status", "").strip()

    valid_statuses = {
        value for value, label in Reservation.STATUS_CHOICES
    }

    if status in valid_statuses:
        reservations = reservations.filter(status=status)

    context = {
        "reservations": reservations,
        "total_bookings": Reservation.objects.count(),
        "total_customers": Customer.objects.count(),
        "total_payments": (
            Payment.objects.aggregate(
                total=Sum("amount")
            )["total"] or Decimal("0.00")
        ),
        "statuses": Reservation.STATUS_CHOICES,
        "selected_status": status,
    }

    return render(
        request,
        "rental/my_portal.html",
        context
    )