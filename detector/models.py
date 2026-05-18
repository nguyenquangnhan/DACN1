from django.db import models
from django.contrib.auth.models import User

class VideoAnalysis(models.Model):
    FILE_TYPES = (
        ('video', 'Video'),
        ('image', 'Hình ảnh'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    upload_file = models.FileField(upload_to='uploads/%Y/%m/%d/', null=True, blank=True)
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, default='video')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # Kết quả từ AI
    confidence_score = models.FloatField(default=0.0)
    is_deepfake = models.BooleanField(default=False)

    # Mã băm của file (dùng để đối soát)
    video_hash = models.CharField(max_length=64, blank=True, default="Processing...")

    # THÊM DÒNG NÀY ĐỂ LƯU TX HASH TRỰC TIẾP (Fix lỗi không hiện UI)
    blockchain_tx_hash = models.CharField(max_length=100, blank=True, default="Pending...")

    def __str__(self):
        return f"{self.file_type} #{self.id}"

class BlockchainRecord(models.Model):
    analysis = models.OneToOneField(VideoAnalysis, on_delete=models.CASCADE, related_name='blockchain_info')
    tx_hash = models.CharField(max_length=100, blank=True)
    block_number = models.IntegerField(null=True, blank=True)
    contract_address = models.CharField(max_length=42, blank=True)