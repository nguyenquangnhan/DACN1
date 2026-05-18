from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
# CHÈN THÊM 2 DÒNG NÀY
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('detector.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),

    # Lưu ý: LogoutView trong Django mới thường yêu cầu chuyển hướng sau khi thoát
    path('logout/', auth_views.LogoutView.as_view(next_page='landing_page'), name='logout'),
]

# ĐOẠN QUAN TRỌNG NHẤT: Cho phép truy cập file Media (Video/Ảnh)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)