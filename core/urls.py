from django.urls import path
from django.conf.urls.static import static
from django.conf import settings
from django.contrib.auth.views import LogoutView
from app.admin import custom_admin_site
from app import views

urlpatterns = [
    path("admin/", custom_admin_site.urls),
    path("", views.Index, name="index"),
    path("add_report/", views.AddReport.as_view(), name="addReport"),
    path("report/<int:pk>/", views.ReportDetail, name="reportDetail"),
    path("report/<int:pk>/edit/", views.EditReport, name="editReport"),
    path("report/<int:pk>/delete/", views.DeleteReport, name="deleteReport"),
    path("manage/reports/", views.ManageReports, name="manageReports"),
    path("manage/reports/<int:pk>/update/", views.UpdateReport, name="updateReport"),
    path("profile/", views.ProfilePage, name="profile"),
    path("profile/edit/", views.ChangeProfile.as_view(), name="editProfile"),
    path("auth/register/", views.Register.as_view(), name="register"),
    path("auth/login/", views.Login.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("manage/settings/", views.SiteSettingsView, name="siteSettings"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)