from django.urls import path
from . import views

# Tên biến BẮT BUỘC phải là urlpatterns (chữ thường toàn bộ, có chữ 's' ở cuối)
# BẮT BUỘC phải nằm trong dấu ngoặc vuông [...]
urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('analyze/', views.upload_video, name='upload_video'),
    path('result/<int:analysis_id>/', views.view_result, name='view_result'),
    path('register/', views.register, name='register'),
]