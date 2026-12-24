from .models import SiteSetting


def site_settings(request):
    try:
        setting = SiteSetting.get_solo()
    except Exception:
        setting = {
            "app_name": "Sistem Pengaduan",
            "tagline": "Layanan Pelaporan & Aspirasi",
            "organization_name": "",
            "logo": None,
            "footer_text": "© 2026 Sistem Pengaduan",
        }
    return {"site_setting": setting}