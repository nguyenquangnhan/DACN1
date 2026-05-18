import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

# Import các công cụ nghiệp vụ
from .forms import CustomUserCreationForm, VideoUploadForm
from .models import VideoAnalysis, BlockchainRecord
from .utils import predict_deepfake, predict_image
from .blockchain import get_video_hash, send_to_blockchain

def landing_page(request):
    """Trang giới thiệu dự án (Fix lỗi AttributeError)"""
    return render(request, 'detector/landing_page.html')

def register(request):
    """Đăng ký tài khoản người dùng Custom"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Tài khoản {username} đã sẵn sàng!')
            return redirect('login')
        else:
            for field in form:
                for error in field.errors:
                    messages.error(request, f"{field.label}: {error}")
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def upload_video(request):
    """Xử lý Logic Upload, AI và Blockchain"""
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Khởi tạo nhưng chưa commit để xử lý thêm
                    analysis = form.save(commit=False)
                    analysis.user = request.user
                    analysis.save() # Lưu trước để có ID và path file

                    file_path = analysis.upload_file.path
                    file_ext = os.path.splitext(file_path)[1].lower()
                    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']

                    # Bước 1: Chạy AI (InceptionV3)
                    if file_ext in image_extensions:
                        analysis.file_type = 'image'
                        raw_score, status = predict_image(file_path)
                    else:
                        analysis.file_type = 'video'
                        raw_score, status = predict_deepfake(file_path)

                    # Bước 2: Tính toán kết quả
                    fake_probability = 1 - raw_score
                    analysis.confidence_score = round(fake_probability * 100, 2)
                    analysis.is_deepfake = fake_probability > 0.5

                    # Bước 3: Định danh File (SHA-256)
                    v_hash = get_video_hash(file_path)
                    analysis.video_hash = v_hash

                    # Bước 4: Niêm phong Blockchain (Ganache)
                    result_str = "Deepfake" if analysis.is_deepfake else "Authentic"
                    tx_hash = send_to_blockchain(v_hash, result_str)

                    if tx_hash and not str(tx_hash).startswith("Kết nối"):
                        analysis.blockchain_tx_hash = tx_hash
                        # Đồng bộ thêm vào bảng BlockchainRecord (cho đúng ERD 14 bảng)
                        BlockchainRecord.objects.create(
                            analysis=analysis,
                            tx_hash=tx_hash
                        )
                        messages.success(request, "Xác thực Blockchain thành công!")
                    else:
                        analysis.blockchain_tx_hash = "Blockchain Error"
                        messages.warning(request, "AI xử lý xong nhưng Blockchain chưa kết nối.")

                    analysis.save() # Lưu kết quả cuối cùng

                return redirect('view_result', analysis_id=analysis.id)

            except Exception as e:
                messages.error(request, f"Lỗi nghiêm trọng: {str(e)}")
                return redirect('upload_video')
    else:
        form = VideoUploadForm()

    return render(request, 'detector/upload.html', {'form': form})

@login_required
def view_result(request, analysis_id):
    """Hiển thị kết quả an toàn"""
    analysis = get_object_or_404(VideoAnalysis, id=analysis_id, user=request.user)
    return render(request, 'detector/result.html', {'analysis': analysis})