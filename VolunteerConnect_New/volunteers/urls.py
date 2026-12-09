from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="volunteers/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("shifts/", views.shift_list, name="shift_list"),
    path("shifts/create/", views.create_shift, name="create_shift"),
    path("shifts/<int:pk>/edit/", views.edit_shift, name="edit_shift"),
    path("shifts/<int:pk>/", views.shift_detail, name="shift_detail"),
    path("shifts/<int:pk>/join/", views.join_shift, name="join_shift"),
    path("shifts/<int:pk>/leave/", views.leave_shift, name="leave_shift"),
    path("shifts/<int:pk>/announcement/", views.add_announcement, name="add_announcement"),
    path("shifts/<int:pk>/availability/", views.availability_api, name="availability_api"),
    path("audit-history/", views.audit_history, name="audit_history"),
]
