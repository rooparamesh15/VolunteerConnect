from django.conf import settings
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    ROLE_CHOICES = [("volunteer", "Volunteer"), ("organizer", "Organizer")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default="volunteer")

    def __str__(self):
        return f"{self.user.username} ({self.role})"

class Shift(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()
    location = models.CharField(max_length=180)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=10)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_shifts")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_at"]

    def __str__(self):
        return self.title

    @property
    def confirmed_count(self):
        return self.registrations.filter(status="confirmed").count()

    @property
    def available_slots(self):
        return max(0, self.capacity - self.confirmed_count)

    @property
    def is_upcoming(self):
        return self.start_at >= timezone.now()

class Registration(models.Model):
    STATUS_CHOICES = [("confirmed", "Confirmed"), ("waitlisted", "Waitlisted"), ("cancelled", "Cancelled")]
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="registrations")
    volunteer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shift_registrations")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="confirmed")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["shift", "volunteer"], name="unique_volunteer_per_shift")]
        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.volunteer} - {self.shift} ({self.status})"

class Announcement(models.Model):
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="announcements")
    message = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]

class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=180)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
