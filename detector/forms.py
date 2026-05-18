from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import VideoAnalysis

# 1. FORM ĐĂNG KÝ: Sửa lại theo ý Nhân - "Sao cũng được"
class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        label="Tên đăng nhập",
        max_length=150,
        help_text="",  # XÓA SẠCH dòng "Required. 150 characters..."
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Nhập tên đăng nhập...',
            'class': 'glass-input' # Để My dễ dàng tùy chỉnh CSS đồng bộ
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Tự động Việt hóa nhãn cho 2 ô mật khẩu mặc định của Django
        if 'password1' in self.fields:
            self.fields['password1'].label = "Mật khẩu"
            self.fields['password1'].help_text = "" # Xóa hướng dẫn mật khẩu phức tạp
        if 'password2' in self.fields:
            self.fields['password2'].label = "Xác nhận mật khẩu"
            self.fields['password2'].help_text = ""


# 2. FORM UPLOAD: Tinh chỉnh cho giao diện Glassmorphism
class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = VideoAnalysis
        fields = ['upload_file']

        widgets = {
            'upload_file': forms.FileInput(attrs={ # Dùng FileInput thay cho ClearableFileInput để gọn hơn
                'class': 'file-input',
                'id': 'file-upload',
                'accept': 'video/*,image/*',
                'onchange': 'updateFileName(this)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super(VideoUploadForm, self).__init__(*args, **kwargs)
        # Bỏ nhãn (label) vì trang Upload đã có tiêu đề và khung kéo thả rồi
        self.fields['upload_file'].label = ""