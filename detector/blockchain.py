from web3 import Web3
import hashlib


def get_video_hash(video_path):
    """Tạo 'vân tay' SHA-256 cho video"""
    sha256_hash = hashlib.sha256()
    try:
        with open(video_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        print(f"Lỗi khi tính Hash file: {e}")
        return None


def send_to_blockchain(video_hash, result):
    # Kết nối tới Ganache (Đảm bảo Ganache đang chạy ở cổng 7545)
    web3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))

    print("--- 1. Đang kiểm tra kết nối Ganache... ---")
    if not web3.is_connected():
        print("LỖI: Không thể kết nối tới Ganache. Hãy kiểm tra cổng 7545!")
        return "Kết nối Blockchain thất bại"

    print(f"--- 2. Đang niêm phong dữ liệu cho: {video_hash[:10]}... ---")
    try:
        # Lấy tài khoản từ Ganache
        account = web3.eth.accounts[0]
        receiver = web3.eth.accounts[1]

        # Cấu hình giao dịch
        tx_params = {
            'from': account,
            'to': receiver,
            'value': 0,
            'gas': 100000,  # Thêm Gas để đảm bảo ghi được dữ liệu vào Data
            'data': web3.to_hex(text=f"Hash:{video_hash}|Res:{result}")
        }

        # Gửi giao dịch
        tx_raw = web3.eth.send_transaction(tx_params)

        # Chuyển mã giao dịch sang dạng Hex để lưu vào Database
        final_tx_hash = web3.to_hex(tx_raw)

        print(f"--- 3. THÀNH CÔNG! Tx Hash: {final_tx_hash} ---")
        return final_tx_hash  # Trả về mã hash cuối cùng cho Views

    except Exception as e:
        print(f"LỖI BLOCKCHAIN PHÁT SINH: {str(e)}")
        return f"Lỗi: {str(e)}"