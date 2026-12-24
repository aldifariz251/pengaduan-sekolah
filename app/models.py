from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    PROFESI_CHOICES = [
        ('Guru', 'Guru'),
        ('Siswa', 'Siswa'),
    ]

    user = models.OneToOneField(User, related_name='profile', on_delete=models.CASCADE)
    nomor_identitas = models.CharField(max_length=30, null=True, blank=True)
    profesi = models.CharField(max_length=50, choices=PROFESI_CHOICES, null=True, blank=True)
    no_telp = models.CharField(max_length=20, null=True, blank=True)
    foto = models.ImageField(upload_to='profile/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return str(self.user)

    class Meta:
        db_table = 'Profile'


class Aduan(models.Model):
    KATEGORI_CHOICES = [
        ('Fasilitas', 'Fasilitas'),
        ('Kebersihan', 'Kebersihan'),
        ('Keamanan', 'Keamanan'),
        ('Lainnya', 'Lainnya'),
    ]

    STATUS_ADUAN_CHOICES = [
        ('Sent', 'Sent'),
        ('Progress', 'Progress'),
        ('Done', 'Done'),
        ('Dennied', 'Dennied'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    kategori = models.CharField(choices=KATEGORI_CHOICES, max_length=100)
    isi_laporan = models.TextField()
    foto = models.ImageField(upload_to='foto/', null=True, blank=True)
    tanggapan = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=100, choices=STATUS_ADUAN_CHOICES, default='Sent')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"#{self.id} - {self.kategori}"

    class Meta:
        db_table = 'Aduan'
        verbose_name = 'Report'
        ordering = ['-created_at']