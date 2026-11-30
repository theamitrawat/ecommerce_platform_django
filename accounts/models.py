
from django.db import models
from django.contrib.auth.models import User
from base.models import BaseModel
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid
from base.emails import send_account_activation_email
from django.db import transaction

class Profile(BaseModel):
    user = models.OneToOneField(User , on_delete=models.CASCADE , related_name="profile")
    is_email_verified = models.BooleanField(default=False)
    email_token = models.CharField(max_length=100 , null=True , blank=True)
    profile_image = models.ImageField(upload_to='profile', blank=True)



@receiver(post_save, sender=User, dispatch_uid='accounts.create_profile_and_send_token')
def send_email_token(sender, instance, created, **kwargs):
    if created:
        email_token = str(uuid.uuid4())
        Profile.objects.create(user=instance, email_token=email_token)
        if instance.email:
            transaction.on_commit(
                lambda: send_account_activation_email(instance.email, email_token)
            )

