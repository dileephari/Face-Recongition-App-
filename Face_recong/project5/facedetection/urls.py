from django.urls import path
from . import views
from .views import logout_view


urlpatterns = [
    path('', views.index, name='home'),
    path("analyze/", views.analyze_face, name="analyze_face"),
    path('register/', views.register,name='register'),
    path('login', views.login_user, name='login'),
    path('logout/', logout_view, name='logout'),
    path("watch/", views.watch_videos, name="watch_videos"),
    path("videos/", views.video_list, name="video_list"),
    path("videos/<int:video_id>/", views.video_detail, name="video_detail"),
    path("door_open/", views.door_open, name="door_open"),
    path('mask_page/', views.mask_page, name='mask_page'),  # പുതിയ page
    path('video_feed/', views.video_feed, name='video_feed'),



]

