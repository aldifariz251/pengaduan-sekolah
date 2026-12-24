from django.contrib import admin
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from .models import Aduan, Profile

try:
    from import_export.admin import ImportExportModelAdmin
except ImportError:
    ImportExportModelAdmin = admin.ModelAdmin


class CustomAdminSite(admin.AdminSite):
    site_header = "17 Report Admin"
    site_title = "17 Report"
    index_title = "Panel Pengelola Aduan"

    @never_cache
    def logout(self, request, extra_context=None):
        if request.method == "POST":
            auth_logout(request)
            return redirect("login")
        return super().logout(request, extra_context=extra_context)


custom_admin_site = CustomAdminSite(name="custom_admin")


class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "nomor_identitas",
        "profesi",
        "no_telp",
        "foto",
        "created_at",
        "updated_at",
    )
    fields = [
        "user",
        "nomor_identitas",
        "profesi",
        "no_telp",
        "foto",
    ]
    search_fields = ("user__username", "user__email", "nomor_identitas", "no_telp")
    list_filter = ("profesi",)


class AduanAdmin(ImportExportModelAdmin, admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "kategori",
        "isi_laporan",
        "tanggapan",
        "foto",
        "status",
        "created_at",
        "updated_at",
    )
    fields = [
        "user",
        "kategori",
        "isi_laporan",
        "tanggapan",
        "status",
        "foto",
    ]
    list_editable = ["status"]
    readonly_fields = ["user", "kategori", "isi_laporan", "foto"]
    search_fields = ("user__username", "isi_laporan", "tanggapan")
    list_filter = ("kategori", "status", "created_at")
    list_per_page = 15


custom_admin_site.register(User)
custom_admin_site.register(Profile, ProfileAdmin)
custom_admin_site.register(Aduan, AduanAdmin)