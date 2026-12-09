
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import RegisterForm, ShiftForm, AnnouncementForm
from .models import Profile, Shift, Registration, Announcement, AuditLog


def get_role(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile.role


def log_action(actor, action, details=""):
    AuditLog.objects.create(
        actor=actor,
        action=action,
        details=details
    )


def home(request):
    shifts = Shift.objects.filter(
        start_at__gte=timezone.now()
    ).order_by("start_at")[:3]

    return render(request, "volunteers/home.html", {
        "shifts": shifts
    })


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            Profile.objects.update_or_create(
                user=user,
                defaults={"role": form.cleaned_data["role"]}
            )

            login(request, user)

            log_action(
                user,
                "Account created",
                f"Role: {form.cleaned_data['role']}"
            )

            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "volunteers/register.html", {
        "form": form
    })


@login_required
def dashboard(request):
    role = get_role(request.user)

    if role == "organizer":
        shifts = Shift.objects.filter(
            created_by=request.user
        ).order_by("-start_at")

        registrations = Registration.objects.filter(
            shift__created_by=request.user
        ).select_related("shift", "volunteer")

    else:
        registrations = Registration.objects.filter(
            volunteer=request.user
        ).select_related("shift")

        shifts = Shift.objects.filter(
            start_at__gte=timezone.now()
        ).order_by("start_at")

    return render(request, "volunteers/dashboard.html", {
        "role": role,
        "shifts": shifts,
        "registrations": registrations
    })


@login_required
def shift_list(request):
    shifts = Shift.objects.filter(
        start_at__gte=timezone.now()
    ).order_by("start_at")

    return render(request, "volunteers/shift_list.html", {
        "shifts": shifts,
        "role": get_role(request.user)
    })


@login_required
def shift_detail(request, pk):
    shift = get_object_or_404(Shift, pk=pk)

    role = get_role(request.user)

    registration = Registration.objects.filter(
        shift=shift,
        volunteer=request.user
    ).exclude(status="cancelled").first()

    print("LOGGED IN USER:", request.user.username)
    print("USER ROLE:", role)

    announcement_form = AnnouncementForm()

    return render(request, "volunteers/shift_detail.html", {
        "shift": shift,
        "registration": registration,
        "role": role,
        "announcement_form": announcement_form
    })


@login_required
def create_shift(request):
    if get_role(request.user) != "organizer":
        return HttpResponseForbidden(
            "Only organizers can create shifts."
        )

    if request.method == "POST":
        form = ShiftForm(request.POST)

        if form.is_valid():
            shift = form.save(commit=False)
            shift.created_by = request.user
            shift.save()

            log_action(
                request.user,
                "Shift created",
                shift.title
            )

            messages.success(
                request,
                "Shift created successfully."
            )

            return redirect("shift_detail", pk=shift.pk)

    else:
        form = ShiftForm()

    return render(request, "volunteers/shift_form.html", {
        "form": form
    })


@login_required
def edit_shift(request, pk):
    shift = get_object_or_404(
        Shift,
        pk=pk,
        created_by=request.user
    )

    if get_role(request.user) != "organizer":
        return HttpResponseForbidden(
            "Only organizers can edit shifts."
        )

    if request.method == "POST":
        form = ShiftForm(request.POST, instance=shift)

        if form.is_valid():
            form.save()

            log_action(
                request.user,
                "Shift updated",
                shift.title
            )

            messages.success(
                request,
                "Shift updated successfully."
            )

            return redirect("shift_detail", pk=shift.pk)
    else:
        form = ShiftForm(instance=shift)

    return render(request, "volunteers/shift_form.html", {
        "form": form,
        "title": "Edit Shift"
    })

@login_required
def join_shift(request, pk):
    if request.method != "POST":
        return redirect("shift_detail", pk=pk)

    if get_role(request.user) != "volunteer":
        return HttpResponseForbidden(
            "Only volunteers can join shifts."
        )

    shift = get_object_or_404(Shift, pk=pk)

    if Registration.objects.filter(
        shift=shift,
        volunteer=request.user
    ).exclude(status="cancelled").exists():

        messages.info(
            request,
            "You are already registered for this shift."
        )

        return redirect("shift_detail", pk=pk)

    overlapping = Registration.objects.filter(
        volunteer=request.user,
        status="confirmed",
        shift__start_at__lt=shift.end_at,
        shift__end_at__gt=shift.start_at
    ).exists()

    if overlapping:
        messages.error(
            request,
            "This shift overlaps with another shift you joined."
        )

        return redirect("shift_detail", pk=pk)

    status = (
        "confirmed"
        if shift.available_slots > 0
        else "waitlisted"
    )

    Registration.objects.create(
        shift=shift,
        volunteer=request.user,
        status=status
    )

    log_action(
        request.user,
        "Joined shift",
        f"{shift.title} ({status})"
    )

    if status == "confirmed":
        messages.success(request, "You joined the shift.")
    else:
        messages.success(
            request,
            "The shift is full. You have been added to the waitlist."
        )

    return redirect("shift_detail", pk=pk)


@login_required
def leave_shift(request, pk):
    if request.method == "POST":
        shift = get_object_or_404(Shift, pk=pk)

        registration = get_object_or_404(
            Registration,
            shift=shift,
            volunteer=request.user
        )

        registration.status = "cancelled"
        registration.save()

        first_waitlisted = Registration.objects.filter(
            shift=shift,
            status="waitlisted"
        ).order_by("joined_at").first()

        if first_waitlisted:
            first_waitlisted.status = "confirmed"
            first_waitlisted.save()

            log_action(
                request.user,
                "Waitlist promoted",
                f"{first_waitlisted.volunteer.username} -> {shift.title}"
            )

        log_action(
            request.user,
            "Left shift",
            shift.title
        )

        messages.success(
            request,
            "Your registration was cancelled."
        )

    return redirect("dashboard")


@login_required
def add_announcement(request, pk):
    shift = get_object_or_404(
        Shift,
        pk=pk,
        created_by=request.user
    )

    if request.method == "POST":
        form = AnnouncementForm(request.POST)

        if form.is_valid():
            item = form.save(commit=False)
            item.shift = shift
            item.created_by = request.user
            item.save()

            log_action(
                request.user,
                "Announcement posted",
                shift.title
            )

            messages.success(
                request,
                "Announcement posted."
            )

    return redirect("shift_detail", pk=pk)


@login_required
def audit_history(request):
    if get_role(request.user) != "organizer":
        return HttpResponseForbidden(
            "Organizer access only."
        )

    logs = AuditLog.objects.select_related("actor")[:100]

    return render(request, "volunteers/audit_history.html", {
        "logs": logs
    })


@login_required
def availability_api(request, pk):
    shift = get_object_or_404(Shift, pk=pk)

    return JsonResponse({
        "available": shift.available_slots,
        "capacity": shift.capacity,
        "confirmed": shift.confirmed_count
    })
