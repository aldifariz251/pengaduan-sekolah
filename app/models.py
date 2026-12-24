from django.db import models
from django.contrib.auth.models import User


class SiteSetting(models.Model):
    app_name = models.CharField(max_length=100, default="Sistem Pengaduan")
    tagline = models.CharField(max_length=200, default="Layanan Pelaporan & Aspirasi", blank=True)
    organization_name = models.CharField(max_length=150, default="Instansi Anda", blank=True)
    logo = models.ImageField(upload_to="site/", null=True, blank=True)
    footer_text = models.CharField(max_length=200, default="© 2026 Sistem Pengaduan", blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.app_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    class Meta:
        db_table = "SiteSetting"
        verbose_name = "Pengaturan Aplikasi"
        verbose_name_plural = "Pengaturan Aplikasi"


class Profile(models.Model):
    ROLE_CHOICES = [
        ("user", "User (Pelapor)"),
        ("admin", "Admin (Petugas / Guru)"),
        ("superadmin", "Superadmin"),
    ]

    PROFESI_CHOICES = [
        ("Guru", "Guru"),
        ("Siswa", "Siswa"),
        ("Staf", "Staf"),
        ("Lainnya", "Lainnya"),
    ]

    user = models.OneToOneField(User, related_name="profile", on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user")
    nomor_identitas = models.CharField(max_length=30, null=True, blank=True)
    profesi = models.CharField(max_length=50, choices=PROFESI_CHOICES, null=True, blank=True)
    no_telp = models.CharField(max_length=20, null=True, blank=True)
    foto = models.ImageField(upload_to="profile/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.user} ({self.get_role_display()})"

    class Meta:
        db_table = "Profile"


class Aduan(models.Model):
    KATEGORI_CHOICES = [
        ("Fasilitas", "Fasilitas"),
        ("Kebersihan", "Kebersihan"),
        ("Keamanan", "Keamanan"),
        ("Lainnya", "Lainnya"),
    ]

    STATUS_ADUAN_CHOICES = [
        ("Sent", "Sent"),
        ("Progress", "Progress"),
        ("Done", "Done"),
        ("Dennied", "Dennied"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    kategori = models.CharField(choices=KATEGORI_CHOICES, max_length=100)
    isi_laporan = models.TextField()
    foto = models.ImageField(upload_to="foto/", null=True, blank=True)
    tanggapan = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=100, choices=STATUS_ADUAN_CHOICES, default="Sent")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"#{self.id} - {self.kategori}"

    class Meta:
        db_table = "Aduan"
        verbose_name = "Report"
        ordering = ["-created_at"]