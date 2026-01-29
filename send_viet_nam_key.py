import uiautomator2 as u2

# Kết nối điện thoại
d = u2.connect() 

# Click vào ô nhập liệu (ví dụ ô tìm kiếm hoặc tin nhắn)
# d(focused=True).click()

# Gõ tiếng Việt trực tiếp
d.set_fastinput_ime(True) # Kích hoạt bàn phím hỗ trợ gõ nhanh
d.clear_text()            # Xóa chữ cũ (nếu cần)
d.send_keys("Chào bạn, đây là Tiếng Việt!")
d.set_fastinput_ime(False) # Trả về bàn phím cũ sau khi xong