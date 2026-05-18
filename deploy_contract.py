import os
import json
from web3 import Web3
from solcx import compile_standard, install_solc

# 1. Cài đặt trình biên dịch Solidity (Chỉ cần chạy 1 lần)
print("Đang kiểm tra/cài đặt trình biên dịch Solidity...")
install_solc("0.8.0")

# 2. Xử lý đường dẫn file (Để tránh lỗi FileNotFoundError)
# Lấy đường dẫn thư mục hiện tại của file deploy_contract.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Kết nối đến file .sol nằm trong thư mục blockchain_contracts
sol_path = os.path.join(BASE_DIR, 'blockchain_contracts', 'DeepTrust.sol')

print(f"Đang đọc file hợp đồng tại: {sol_path}")

try:
    with open(sol_path, "r", encoding="utf-8") as file:
        contract_source_code = file.read()
except FileNotFoundError:
    print(f"❌ LỖI: Không tìm thấy file tại {sol_path}")
    print("Vui lòng kiểm tra lại tên thư mục 'blockchain_contracts' và file 'DeepTrust.sol'")
    exit()

# 3. Biên dịch code sang dạng máy có thể hiểu (Bytecode và ABI)
print("Đang biên dịch hợp đồng...")
compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"DeepTrust.sol": {"content": contract_source_code}},
        "settings": {
            "outputSelection": {
                "*": {"*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]}
            }
        },
    },
    solc_version="0.8.0",
)

# 4. Trích xuất thông tin Bytecode và ABI
# Lưu ý: Tên ở đây phải khớp với tên 'contract DeepfakeRegistry' trong file .sol
contract_name = "DeepfakeRegistry"
bytecode = compiled_sol["contracts"]["DeepTrust.sol"][contract_name]["evm"]["bytecode"]["object"]
abi = compiled_sol["contracts"]["DeepTrust.sol"][contract_name]["abi"]

# 5. Kết nối với Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
if not w3.is_connected():
    print("❌ LỖI: Không thể kết nối với Ganache. Hãy đảm bảo phần mềm Ganache đang mở và RPC Server là 127.0.0.1:7545")
    exit()

# 6. Deploy hợp đồng lên mạng
account = w3.eth.accounts[0] # Sử dụng địa chỉ ví đầu tiên trong Ganache
DeepTrust = w3.eth.contract(abi=abi, bytecode=bytecode)

print("🚀 Đang triển khai hợp đồng lên Blockchain Ganache...")
# Gửi giao dịch khởi tạo hợp đồng
tx_hash = DeepTrust.constructor().transact({'from': account})
# Đợi xác nhận từ hệ thống
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

# 7. Kết quả và Lưu trữ
print("-" * 30)
print(f"✅ DEPLOY THÀNH CÔNG!")
print(f"📍 Địa chỉ hợp đồng (Contract Address): {tx_receipt.contractAddress}")
print("-" * 30)

# Tự động lưu ABI và Address ra file để Django đọc
info_file_path = os.path.join(BASE_DIR, "contract_info.json")
with open(info_file_path, "w") as f:
    json.dump({"address": tx_receipt.contractAddress, "abi": abi}, f)

print(f"💾 Đã lưu thông tin hợp đồng vào file: {info_file_path}")