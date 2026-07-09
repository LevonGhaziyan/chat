import os
import uuid
from django.db import models
from django.contrib.auth.models import User
from simple_history.models import HistoricalRecords


def profile_image_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    unique_name = f"{uuid.uuid4()}.{ext}"
    return os.path.join('profile_pics/', unique_name)

class ChatUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.ImageField(upload_to=profile_image_upload_path, null=True, blank=True)
    email_verified = models.BooleanField(default=False)

    history = HistoricalRecords()

    def __str__(self):
        return self.user.username