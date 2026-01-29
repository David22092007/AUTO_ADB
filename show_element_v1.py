import xml.etree.ElementTree as ET
import os
import cv2
import re
from PIL import Image
import matplotlib.pyplot as plt
# 1. Lấy dữ liệu từ điện thoại
def get_android_data():
    print("Đang lấy dữ liệu từ điện thoại...")
    os.system("adb shell uiautomator dump /sdcard/view.xml")
    os.system("adb pull /sdcard/view.xml .")
    os.system("adb shell screencap -p /sdcard/screen.png")
    os.system("adb pull /sdcard/screen.png .")
def draw_elements():
   
   # Đọc file XML và Ảnh
   tree = ET.parse('view.xml')
   root = tree.getroot()
   img = cv2.imread('screen.png')
   img_ = Image.open('screen.png')
   
   # Duyệt qua tất cả các node 'node' trong XML
   for node in root.iter('node'):  
        
    # Lấy tọa độ từ attribute 'bounds' (định dạng: [x1,y1][x2,y2])
    bounds = node.get('bounds')
    resource_id = node.get('resource-id')
    
    # Dùng Regex để tách số từ chuỗi [x1,y1][x2,y2]
    coords = re.findall(r'\d+', bounds)
    if coords:
        x1, y1, x2, y2 = map(int, coords)
        try:
            cropped_img = img_.crop((x1, y1, x2, y2))

            # 4. Lưu hoặc hiển thị ảnh đã cắt
            cropped_img.save(f'image\\cropped_sample_{x1}_{y1}_{x2}_{y2}.png')
        except:
            None 
if __name__ == "__main__":
    get_android_data()
    draw_elements()