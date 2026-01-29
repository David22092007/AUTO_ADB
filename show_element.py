import xml.etree.ElementTree as ET
import os
import cv2
import re

# 1. Lấy dữ liệu từ điện thoại
import uiautomator2 as u2
import os

import uiautomator2 as u2
import os

def get_android_data():
    print("🚀 Đang kết nối và lấy dữ liệu bằng uiautomator2...")
    # Kết nối tới thiết bị đầu tiên tìm thấy qua ADB
    d = u2.connect() 
    
    try:
        # Cách sửa lỗi: Sử dụng đúng tên thuộc tính cho bản u2 mới
        # Thường là 'wait_for_idle' hoặc đặt trực tiếp khi dump
        d.settings['wait_for_idle'] = False 
    except AttributeError:
        # Nếu vẫn báo lỗi attribute, ta sẽ bỏ qua và xử lý ở bước dump
        pass

    print("📸 Đang chụp ảnh màn hình...")
    d.screenshot("screen.png")

    print("📄 Đang lấy XML (Bypass Idle)...")
    # compressed=True giúp lấy XML nhanh hơn và gọn hơn
    xml_data = d.dump_hierarchy(compressed=True)
    
    with open("view.xml", "w", encoding="utf-8") as f:
        f.write(xml_data)
        
    print("✅ Thành công: Đã lưu view.xml và screen.png")
def draw_elements():
    # Đọc file XML và Ảnh gốc
    if not os.path.exists('view.xml') or not os.path.exists('screen.png'):
        print("❌ Không tìm thấy file dữ liệu!")
        return

    tree = ET.parse('view.xml')
    root = tree.getroot()
    
    # Đọc ảnh bằng OpenCV để vẽ
    img = cv2.imread('screen.png')
    
    print("🎨 Đang vẽ các khung element...")

    # Duyệt qua tất cả các node 'node' trong XML
    for node in root.iter('node'):
        bounds = node.get('bounds')
        
        # Tách tọa độ [x1,y1][x2,y2]
        coords = re.findall(r'\d+', bounds)
        if coords:
            x1, y1, x2, y2 = map(int, coords)
            
            # Vẽ hình chữ nhật lên ảnh: (ảnh, điểm đầu, điểm cuối, màu sắc BGR, độ dày)
            # Màu xanh lá (0, 255, 0), độ dày 2 pixel
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # (Tùy chọn) Viết ID của element lên ảnh nếu có
            resource_id = node.get('resource-id')
            if resource_id and "" in resource_id:
                short_id = resource_id.split('/')[-1] # Lấy tên ngắn gọn
                cv2.putText(img, short_id, (x1, y1 - 5), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

    # Lưu kết quả ra file mới
    cv2.imwrite('screen_detected.png', img)
    print("✅ Đã xong! Hãy mở file 'screen_detected.png' để xem kết quả.")
    
    # Hiển thị ảnh lên cửa sổ (nếu bạn chạy trên máy tính có màn hình)
    cv2.imshow('Detected Elements', cv2.resize(img, (0,0), fx=0.5, fy=0.5)) # Resize 50% cho dễ nhìn
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    get_android_data()
    draw_elements()