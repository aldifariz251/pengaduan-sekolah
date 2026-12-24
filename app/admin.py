from django.contrib import admin
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from .models import Aduan, Profile, SiteSetting
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.hashers import identify_hasher


class CustomUserAdmin(UserAdmin):
    def save_model(self, request, obj, form, change):
        raw_password = form.cleaned_data.get("password")
        if raw_password:
            try:
                identify_hasher(raw_password)
            except ValueError:
                # Jika masih teks biasa (bukan hash valid), hash otomatis sebelum disimpan
                obj.set_password(raw_password)
        super().save_model(request, obj, form, change)

try:
    from import_export.admin import ImportExportModelAdmin
except ImportError:
    ImportExportModelAdmin = admin.ModelAdmin


@method_decorator(never_cache, name="logout")
class CustomAdminSite(admin.AdminSite):
    site_header = "Panel Administrasi"
    site_title = "Sistem Pengaduan"
    index_title = "Manajemen Sistem & Pengaduan"

    def logout(self, request, extra_context=None):
        if request.method == "POST":
            auth_logout(request)
            return redirect("login")
        return super().logout(request, extra_context=extra_context)


custom_admin_site = CustomAdminSite(name="custom_admin")


class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ("app_name", "organization_name", "tagline", "updated_at")
    fields = ("app_name", "tagline", "organization_name", "logo", "footer_text")

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser and not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "role",
        "nomor_identitas",
        "profesi",
        "no_telp",
        "foto",
        "created_at",
        "updated_at",
    )
    fields = [
        "user",
        "role",
        "nomor_identitas",
        "profesi",
        "no_telp",
        "foto",
    ]
    list_editable = ["role"]
    search_fields = ("user__username", "user__email", "nomor_identitas", "no_telp")
    list_filter = ("role", "profesi")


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


custom_admin_site.register(Profile, ProfileAdmin)
custom_admin_site.register(Aduan, AduanAdmin)
custom_admin_site.register(SiteSetting, SiteSettingAdmin)
custom_admin_site.register(User, CustomUserAdmin)