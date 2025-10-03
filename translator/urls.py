from django.urls import path
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('upload/', views.UploadView.as_view(), name='upload'),
    path('history/', views.HistoryView.as_view(), name='history'),
    path('download/<int:job_id>/', views.DownloadView.as_view(), name='download'),
    path('status/<int:job_id>/', views.StatusView.as_view(), name='status'),
    path('api/translate/', views.TranslateAPIView.as_view(), name='api-translate'),
]
