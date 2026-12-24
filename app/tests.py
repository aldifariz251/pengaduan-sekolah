from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from .models import Aduan, Profile, SiteSetting


class AppWorkflowTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.password = "KuatPass123!@#"

        # Akun pelapor (role="user")
        self.user = User.objects.create_user(
            username="pelapor1",
            email="pelapor1@example.com",
            password=self.password,
        )

        # Akun pelapor lain untuk uji isolasi kepemilikan aduan
        self.other_user = User.objects.create_user(
            username="pelapor2",
            email="pelapor2@example.com",
            password=self.password,
        )

        # Akun admin / guru (role="admin")
        self.admin_user = User.objects.create_user(
            username="guru_admin",
            email="guru@example.com",
            password=self.password,
        )
        self.admin_user.profile.role = "admin"
        self.admin_user.profile.save()

        # Akun superadmin (role="superadmin")
        self.superadmin_user = User.objects.create_user(
            username="super_admin",
            email="super@example.com",
            password=self.password,
        )
        self.superadmin_user.profile.role = "superadmin"
        self.superadmin_user.profile.save()

    def test_auth_register_weak_password_and_login(self):
        # Gagal jika password terlalu lemah / umum
        bad_resp = self.client.post(
            reverse("register"),
            {
                "username": "user_lemah",
                "email": "lemah@example.com",
                "password": "123",
                "password2": "123",
            },
        )
        self.assertEqual(bad_resp.status_code, 302)
        self.assertFalse(User.objects.filter(username="user_lemah").exists())

        # Berhasil jika data dan password valid
        ok_resp = self.client.post(
            reverse("register"),
            {
                "username": "user_baru",
                "email": "baru@example.com",
                "password": self.password,
                "password2": self.password,
            },
        )
        self.assertRedirects(ok_resp, reverse("login"))
        created_user = User.objects.get(username="user_baru")
        self.assertEqual(created_user.profile.role, "user")

        # Login dengan akun baru
        login_resp = self.client.post(
            reverse("login"),
            {"username": "user_baru", "password": self.password},
        )
        self.assertRedirects(login_resp, reverse("index"))

    def test_unauthenticated_user_redirected_to_login(self):
        resp = self.client.get(reverse("index"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("login"), resp["Location"])

    def test_user_create_and_view_own_report(self):
        self.client.login(username="pelapor1", password=self.password)

        resp = self.client.post(
            reverse("addReport"),
            {
                "kategori": "Fasilitas",
                "isi_laporan": "Lampu kelas rusak dan berkedip.",
            },
        )
        self.assertRedirects(resp, reverse("index"))

        aduan = Aduan.objects.get(user=self.user)
        self.assertEqual(aduan.kategori, "Fasilitas")
        self.assertEqual(aduan.status, "Sent")

        # Pemilik dapat melihat detail; pelapor lain mendapat 404
        detail_resp = self.client.get(reverse("reportDetail", args=[aduan.pk]))
        self.assertEqual(detail_resp.status_code, 200)

        self.client.login(username="pelapor2", password=self.password)
        other_resp = self.client.get(reverse("reportDetail", args=[aduan.pk]))
        self.assertEqual(other_resp.status_code, 404)

    def test_edit_and_delete_only_when_status_is_sent(self):
        aduan = Aduan.objects.create(
            user=self.user,
            kategori="Kebersihan",
            isi_laporan="Sampah menumpuk di belakang ruang.",
            status="Sent",
        )
        self.client.login(username="pelapor1", password=self.password)

        # Edit saat status Sent -> berhasil
        edit_resp = self.client.post(
            reverse("editReport", args=[aduan.pk]),
            {
                "kategori": "Kebersihan",
                "isi_laporan": "Sampah menumpuk dan perlu segera diangkut.",
            },
        )
        self.assertRedirects(edit_resp, reverse("reportDetail", args=[aduan.pk]))
        aduan.refresh_from_db()
        self.assertEqual(aduan.isi_laporan, "Sampah menumpuk dan perlu segera diangkut.")

        # Ubah status menjadi Progress -> edit & hapus harus dikunci
        aduan.status = "Progress"
        aduan.save()

        locked_edit = self.client.post(
            reverse("editReport", args=[aduan.pk]),
            {
                "kategori": "Kebersihan",
                "isi_laporan": "Percobaan edit saat Progress.",
            },
        )
        self.assertRedirects(locked_edit, reverse("reportDetail", args=[aduan.pk]))
        aduan.refresh_from_db()
        self.assertEqual(aduan.isi_laporan, "Sampah menumpuk dan perlu segera diangkut.")

        locked_delete = self.client.post(reverse("deleteReport", args=[aduan.pk]))
        self.assertRedirects(locked_delete, reverse("reportDetail", args=[aduan.pk]))
        self.assertTrue(Aduan.objects.filter(pk=aduan.pk).exists())

        # Kembalikan ke Sent -> hapus / batalkan berhasil
        aduan.status = "Sent"
        aduan.save()
        del_resp = self.client.post(reverse("deleteReport", args=[aduan.pk]))
        self.assertRedirects(del_resp, reverse("index"))
        self.assertFalse(Aduan.objects.filter(pk=aduan.pk).exists())

    def test_role_permissions_and_site_settings(self):
        aduan = Aduan.objects.create(
            user=self.user,
            kategori="Keamanan",
            isi_laporan="Gerbang samping terbuka.",
            status="Sent",
        )

        # 1. User biasa ditolak masuk ke manageReports dan siteSettings
        self.client.login(username="pelapor1", password=self.password)
        self.assertRedirects(self.client.get(reverse("manageReports")), reverse("index"))
        self.assertRedirects(self.client.get(reverse("siteSettings")), reverse("index"))

        # 2. Admin bisa masuk ke manageReports & update status/tanggapan, tapi ditolak ke siteSettings
        self.client.login(username="guru_admin", password=self.password)
        self.assertEqual(self.client.get(reverse("manageReports")).status_code, 200)
        self.assertRedirects(self.client.get(reverse("siteSettings")), reverse("index"))

        upd_resp = self.client.post(
            reverse("updateReport", args=[aduan.pk]),
            {"status": "Done", "tanggapan": "Gerbang sudah dikunci kembali."},
        )
        self.assertRedirects(upd_resp, reverse("manageReports"))
        aduan.refresh_from_db()
        self.assertEqual(aduan.status, "Done")
        self.assertEqual(aduan.tanggapan, "Gerbang sudah dikunci kembali.")

        # 3. Superadmin bisa mengakses siteSettings dan memperbarui identitas aplikasi
        self.client.login(username="super_admin", password=self.password)
        self.assertEqual(self.client.get(reverse("siteSettings")).status_code, 200)

        set_resp = self.client.post(
            reverse("siteSettings"),
            {
                "app_name": "Lapor Sekolah",
                "tagline": "Suara Siswa & Guru",
                "organization_name": "SMK Negeri Contoh",
                "footer_text": "© 2026 SMK Negeri Contoh",
            },
        )
        self.assertRedirects(set_resp, reverse("siteSettings"))
        setting = SiteSetting.get_solo()
        self.assertEqual(setting.app_name, "Lapor Sekolah")
        self.assertEqual(setting.organization_name, "SMK Negeri Contoh")