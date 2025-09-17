from django.contrib import admin
from .models import UploadedImage, FaceAnalysis, Profile, ClassVideo

admin.site.register(UploadedImage)
admin.site.register(FaceAnalysis)
admin.site.register(Profile)
admin.site.register(ClassVideo)