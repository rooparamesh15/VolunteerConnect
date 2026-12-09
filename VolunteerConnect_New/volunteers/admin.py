from django.contrib import admin
from .models import Profile, Shift, Registration, Announcement, AuditLog

admin.site.register(Profile)
admin.site.register(Shift)
admin.site.register(Registration)
admin.site.register(Announcement)
admin.site.register(AuditLog)
