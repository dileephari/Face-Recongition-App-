from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator


class UploadedImage(models.Model):
    image = models.ImageField(upload_to="uploads/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image {self.id} uploaded on {self.uploaded_at}"


class FaceAnalysis(models.Model):
    image = models.ForeignKey(UploadedImage, on_delete=models.CASCADE, related_name="analyses")
    emotion = models.CharField(max_length=50)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20)
    race = models.CharField(max_length=50)
    analyzed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Analysis of Image {self.image.id} at {self.analyzed_at}"
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    face_image = models.ImageField(upload_to="faces/", blank=True, null=True)  # signup face

    def __str__(self):
        return self.user.username
    

class ClassVideo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="class_videos")
    title = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    video = models.FileField(
        upload_to="videos/",
        validators=[FileExtensionValidator(allowed_extensions=['mp4'])]
    )

    def __str__(self):
        return f"{self.user.username} - {self.title if self.title else 'Untitled'}"
    

    
