from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.views import View
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from .decorators import role_required
from .models import Aduan, Profile, SiteSetting
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


MAX_UPLOAD_SIZE_MB = 5


def _validate_image(uploaded_file):
    if not uploaded_file:
        return None
    if uploaded_file.size > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        return f"Ukuran gambar maksimal {MAX_UPLOAD_SIZE_MB} MB."
    content_type = getattr(uploaded_file, "content_type", "") or ""
    if not content_type.startswith("image/"):
        return "File yang diunggah harus berupa gambar."
    return None


@login_required
def Index(request):
    kategori = request.GET.get("kategori", "").strip()
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()

    aduan_qs = Aduan.objects.filter(user=request.user)

    if kategori:
        aduan_qs = aduan_qs.filter(kategori=kategori)
    if status:
        aduan_qs = aduan_qs.filter(status=status)
    if q:
        aduan_qs = aduan_qs.filter(
            Q(isi_laporan__icontains=q) | Q(tanggapan__icontains=q)
        )

    status_counts_raw = dict(
        aduan_qs.values_list("status")
        .annotate(total=Count("id"))
        .values_list("status", "total")
    )
    stats = {
        "total": aduan_qs.count(),
        "sent": status_counts_raw.get("Sent", 0),
        "progress": status_counts_raw.get("Progress", 0),
        "done": status_counts_raw.get("Done", 0),
        "dennied": status_counts_raw.get("Dennied", 0),
    }

    paginator = Paginator(aduan_qs, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "obj": page_obj,
        "stats": stats,
        "kategori_choices": [c[0] for c in Aduan.KATEGORI_CHOICES],
        "status_choices": [c[0] for c in Aduan.STATUS_ADUAN_CHOICES],
        "selected_kategori": kategori,
        "selected_status": status,
        "search_query": q,
        "query_string": query_params.urlencode(),
    }
    return render(request, "pages/v_index.html", context)


@login_required
@role_required("admin", "superadmin")
def ManageReports(request):
    kategori = request.GET.get("kategori", "").strip()
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()

    aduan_qs = Aduan.objects.select_related("user", "user__profile").all()

    if kategori:
        aduan_qs = aduan_qs.filter(kategori=kategori)
    if status:
        aduan_qs = aduan_qs.filter(status=status)
    if q:
        aduan_qs = aduan_qs.filter(
            Q(user__username__icontains=q)
            | Q(isi_laporan__icontains=q)
            | Q(tanggapan__icontains=q)
        )

    status_counts_raw = dict(
        aduan_qs.values_list("status")
        .annotate(total=Count("id"))
        .values_list("status", "total")
    )
    stats = {
        "total": aduan_qs.count(),
        "sent": status_counts_raw.get("Sent", 0),
        "progress": status_counts_raw.get("Progress", 0),
        "done": status_counts_raw.get("Done", 0),
        "dennied": status_counts_raw.get("Dennied", 0),
    }

    paginator = Paginator(aduan_qs, 8)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "obj": page_obj,
        "stats": stats,
        "kategori_choices": [c[0] for c in Aduan.KATEGORI_CHOICES],
        "status_choices": [c[0] for c in Aduan.STATUS_ADUAN_CHOICES],
        "selected_kategori": kategori,
        "selected_status": status,
        "search_query": q,
        "query_string": query_params.urlencode(),
    }
    return render(request, "pages/v_manage_reports.html", context)


@login_required
@role_required("admin", "superadmin")
def UpdateReport(request, pk):
    if request.method != "POST":
        return redirect("manageReports")

    aduan = get_object_or_404(Aduan, pk=pk)
    new_status = request.POST.get("status", "").strip()
    tanggapan = request.POST.get("tanggapan", "").strip()

    valid_statuses = {choice[0] for choice in Aduan.STATUS_ADUAN_CHOICES}
    if new_status not in valid_statuses:
        messages.error(request, "Status aduan tidak valid.")
        return redirect("manageReports")

    aduan.status = new_status
    aduan.tanggapan = tanggapan or None
    aduan.save()

    messages.success(request, f"Aduan #{aduan.id} berhasil diperbarui.")
    next_url = request.POST.get("next", "").strip()
    if next_url.startswith("/manage/reports/"):
        return redirect(next_url)
    return redirect("manageReports")


@login_required
def EditReport(request, pk):
    aduan = get_object_or_404(Aduan, pk=pk, user=request.user)

    if aduan.status != "Sent":
        messages.error(
            request,
            f"Aduan #{aduan.id} sudah berstatus '{aduan.status}' sehingga tidak dapat diedit lagi.",
        )
        return redirect("reportDetail", pk=aduan.pk)

    if request.method == "POST":
        kategori = request.POST.get("kategori", "").strip()
        isi_laporan = request.POST.get("isi_laporan", "").strip()
        foto = request.FILES.get("foto")
        hapus_foto = request.POST.get("hapus_foto") == "on"

        if not kategori or not isi_laporan:
            messages.error(request, "Kategori dan isi aduan wajib diisi.")
            return redirect("editReport", pk=aduan.pk)

        if foto:
            err_msg = _validate_image(foto)
            if err_msg:
                messages.error(request, err_msg)
                return redirect("editReport", pk=aduan.pk)
            if aduan.foto:
                aduan.foto.delete(save=False)
            aduan.foto = foto
        elif hapus_foto and aduan.foto:
            aduan.foto.delete(save=False)
            aduan.foto = None

        aduan.kategori = kategori
        aduan.isi_laporan = isi_laporan
        aduan.save()

        messages.success(request, f"Aduan #{aduan.id} berhasil diperbarui.")
        return redirect("reportDetail", pk=aduan.pk)

    return render(
        request,
        "pages/v_edit_report.html",
        {
            "aduan": aduan,
            "kategori_choices": [c[0] for c in Aduan.KATEGORI_CHOICES],
        },
    )


@login_required
def DeleteReport(request, pk):
    if request.method != "POST":
        return redirect("reportDetail", pk=pk)

    aduan = get_object_or_404(Aduan, pk=pk, user=request.user)

    if aduan.status != "Sent":
        messages.error(
            request,
            f"Aduan #{aduan.id} sudah berstatus '{aduan.status}' sehingga tidak dapat dibatalkan.",
        )
        return redirect("reportDetail", pk=aduan.pk)

    if aduan.foto:
        aduan.foto.delete(save=False)
    aduan_id = aduan.id
    aduan.delete()

    messages.success(request, f"Aduan #{aduan_id} berhasil dibatalkan.")
    return redirect("index")


@login_required
def ReportDetail(request, pk):
    user_role = getattr(getattr(request.user, "profile", None), "role", "user")
    if request.user.is_superuser or user_role in ("admin", "superadmin"):
        aduan = get_object_or_404(Aduan, pk=pk)
    else:
        aduan = get_object_or_404(Aduan, pk=pk, user=request.user)

    return render(request, "pages/v_detail.html", {"aduan": aduan})


class AddReport(LoginRequiredMixin, View):
    def get(self, request):
        return render(
            request,
            "pages/v_insert.html",
            {"kategori_choices": [c[0] for c in Aduan.KATEGORI_CHOICES]},
        )

    def post(self, request):
        kategori = request.POST.get("kategori", "").strip()
        isi_laporan = request.POST.get("isi_laporan", "").strip()
        foto = request.FILES.get("foto")

        if not kategori or not isi_laporan:
            messages.error(request, "Kategori dan isi aduan wajib diisi.")
            return redirect("addReport")

        err_msg = _validate_image(foto)
        if err_msg:
            messages.error(request, err_msg)
            return redirect("addReport")

        Aduan.objects.create(
            kategori=kategori,
            isi_laporan=isi_laporan,
            user=request.user,
            foto=foto,
        )
        messages.success(request, "Aduan berhasil disubmit!")
        return redirect("index")


@login_required
def ProfilePage(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "pages/v_profile.html", {"profile": profile})


class ChangeProfile(LoginRequiredMixin, View):
    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return render(
            request,
            "pages/v_changeProfile.html",
            {
                "profile": profile,
                "profesi_choices": [c[0] for c in Profile.PROFESI_CHOICES],
            },
        )

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        nomor_identitas = request.POST.get("nomor_identitas", "").strip() or None
        profesi = request.POST.get("profesi", "").strip() or None
        no_telp = request.POST.get("no_telp", "").strip() or None
        foto = request.FILES.get("foto")

        if foto:
            err_msg = _validate_image(foto)
            if err_msg:
                messages.error(request, err_msg)
                return redirect("editProfile")
            profile.foto = foto

        profile.nomor_identitas = nomor_identitas
        profile.profesi = profesi
        profile.no_telp = no_telp
        profile.save()

        messages.success(request, "Profile berhasil diupdate!")
        return redirect("profile")


class Register(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect("index")
        return render(request, "pages/auth/v_register.html")

    def post(self, request):
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username or not email or not password:
            messages.error(request, "Semua kolom wajib diisi.")
            return redirect("register")

        if User.objects.filter(username=username).exists() or User.objects.filter(email=email).exists():
            messages.error(request, "Username atau email sudah terdaftar.")
            return redirect("register")

        if password != password2:
            messages.error(request, "Konfirmasi password tidak cocok.")
            return redirect("register")

        # validasi password user agar sama seperti validasi password admin 
        temp_user = User(username=username, email=email)
        try:
            validate_password(password, user=temp_user)
        except ValidationError as exc:
            for err in exc.messages:
                messages.error(request, err)
            return redirect("register")

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, f"Akun {username} berhasil dibuat. Silakan login.")
        return redirect("login")


class Login(View):
    def get(self, request):
        if request.user.is_authenticated:
            user_role = getattr(getattr(request.user, "profile", None), "role", "user")
            if request.user.is_superuser or user_role == "superadmin":
                return redirect("siteSettings")
            if user_role == "admin":
                return redirect("manageReports")
            return redirect("index")
        return render(request, "pages/auth/v_login.html")

    def post(self, request):
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            user_role = getattr(getattr(user, "profile", None), "role", "user")
            messages.success(request, f"Login berhasil, halo {username}!")
            if request.user.is_superuser or user_role == "superadmin":
                return redirect("siteSettings")
            if user_role == "admin":
                return redirect("manageReports")
            return redirect("index")

        messages.error(request, "Username atau password tidak valid.")
        return redirect("login")

@login_required
@role_required("superadmin")
def SiteSettingsView(request):
    setting = SiteSetting.get_solo()

    if request.method == "POST":
        app_name = request.POST.get("app_name", "").strip()
        tagline = request.POST.get("tagline", "").strip()
        organization_name = request.POST.get("organization_name", "").strip()
        footer_text = request.POST.get("footer_text", "").strip()
        logo = request.FILES.get("logo")

        if not app_name:
            messages.error(request, "Nama aplikasi wajib diisi.")
            return redirect("siteSettings")

        if logo:
            err_msg = _validate_image(logo)
            if err_msg:
                messages.error(request, err_msg)
                return redirect("siteSettings")
            setting.logo = logo

        setting.app_name = app_name
        setting.tagline = tagline
        setting.organization_name = organization_name
        setting.footer_text = footer_text
        setting.save()

        messages.success(request, "Identitas aplikasi berhasil diperbarui.")
        return redirect("siteSettings")

    return render(request, "pages/v_site_settings.html", {"setting": setting})