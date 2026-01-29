import subprocess

def send_text_vietnamese(text):
    # Sử dụng list giúp subprocess tự xử lý khoảng trắng và ký tự đặc biệt
    cmd = [
        "adb", "shell", "am", "broadcast",
        "-a", "ADB_INPUT_TEXT",
        "--es", "msg", text
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if "result=0" in result.stdout:
        print(f"Đã gửi lệnh nhập liệu: {text}")
    else:
        print("Có lỗi xảy ra:", result.stderr)

# Chạy thử
send_text_vietnamese("Chào bạn, đây là tiếng Việt")