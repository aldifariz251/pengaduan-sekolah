from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile


@receiver(post_save, sender=User)
def sync_user_profile(sender, instance, created, **kwargs):
    if created:
        default_role = "superadmin" if instance.is_superuser else ("admin" if instance.is_staff else "user")
        Profile.objects.get_or_create(user=instance, defaults={"role": default_role})


@receiver(post_save, sender=Profile)
def sync_user_flags_from_role(sender, instance, **kwargs):
    user = instance.user
    if not user:
        return

    should_be_staff = instance.role in ("admin", "superadmin")
    should_be_super = instance.role == "superadmin"

    if user.is_staff != should_be_staff or user.is_superuser != should_be_super:
        User.objects.filter(pk=user.pk).update(
            is_staff=should_be_staff,
            is_superuser=should_be_super,
        )