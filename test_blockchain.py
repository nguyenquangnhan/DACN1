import json
from web3 import Web3

# 1. Kết nối
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# 2. Đọc thông tin hợp đồng vừa deploy
with open("contract_info.json", "r") as f:
    info = json.load(f)

# 3. Khởi tạo đối tượng hợp đồng
contract = w3.eth.contract(address=info['address'], abi=info['abi'])
account = w3.eth.accounts[0]

# 4. GỬI THỬ DỮ LIỆU GIẢ LẬP
# Giả sử video có mã hash là 'NHAN_TEST_123' và kết quả là 'FAKE'
print("Đang gửi dữ liệu test lên Blockchain...")
tx_hash = contract.functions.recordAnalysis("NHAN_TEST_123", "FAKE").transact({'from': account})

# Đợi xác nhận
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
print(f"Thành công! Mã giao dịch: {w3.to_hex(receipt.transactionHash)}")