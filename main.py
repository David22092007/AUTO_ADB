import os
import re
import cv2
import json
import time
import shutil 

import subprocess
import numpy as np
from PIL import Image
from glob import glob
import uiautomator2 as u2

import matplotlib.pyplot as plt
import xml.etree.ElementTree as ET

from vietocr.tool.config import Cfg
from vietocr.tool.predictor import Predictor

def run_adb_command(command):
    # command là một danh sách các từ khóa, ví dụ: ["adb", "devices"]
    result = subprocess.run(command, capture_output=True, text=True)
    
    if result.returncode == 0:
        return result.stdout.strip()
    else:
        return f"Lỗi: {result.stderr.strip()}"
def xml_to_json(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    nodes_list = []

    # Duyệt qua tất cả các thẻ 'node'
    for node in root.iter('node'):
        # Lấy tất cả thuộc tính của node đó (text, resource-id, bounds, class, etc.)
        node_data = node.attrib 
        nodes_list.append(node_data)

    # Chuyển danh sách thành chuỗi JSON (indent=4 để dễ đọc)
    with open('view.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(nodes_list, indent=4, ensure_ascii=False))    
    return json.dumps(nodes_list, indent=4, ensure_ascii=False)    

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
def create_folder(name):
    if not os.path.exists(name):
        os.mkdir(name)
    else:
        None
def find_possition(text):
    # 1. Tải cấu hình mặc định của model vgg_transformer
    config = Cfg.load_config_from_name('vgg_transformer')

    # 2. CHỈNH SỬA CẤU HÌNH TRƯỚC KHI KHỞI TẠO MODEL
    # Ép buộc sử dụng CPU để tránh lỗi CUDA
    config['device'] = 'cpu' 

    # Nếu bạn dùng weights mặc định của hệ thống thì để True
    # Nếu bạn tự load file pth riêng mà chưa train xong thì mới để False
    config['cnn']['pretrained'] = True 

    # 3. KHỞI TẠO PREDICTOR 
    # Lúc này model sẽ được load trực tiếp vào CPU
    detector = Predictor(config)

    # 4. ĐƯỜNG DẪN ẢNH
    # Hãy đảm bảo file 'sample.png' nằm cùng thư mục với file code này
    list_path = glob('image\\*.png', recursive=False)
    for img_path in list_path:
        try:
            img = Image.open(img_path)
            
            # 5. NHẬN DIỆN CHỮ
            s = detector.predict(img)
            
            if s==text:
                x1,y1,x2,y2=((img_path.replace('image\cropped_sample_','')).replace('.png','')).split('_')
                return x1,y1,x2,y2
        except:
            None    

def defind_similar_possision(input_fill_path,path_of_list_image):
    template = cv2.imread(input_fill_path)
    gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    h_t, w_t = gray_template.shape
    ratio_template = round(w_t / h_t, 2) # Tỉ lệ ngang/dọc của icon
    print (ratio_template)

    list_path = glob(f'{path_of_list_image}/*.png')

    print(f"Mẫu: {w_t}x{h_t} (Tỉ lệ: {ratio_template})")
    print (list_path)
    for path in list_path:
        
        try:
            large_img = cv2.imread(path)
            if large_img is None: continue
            
            h_l, w_l = large_img.shape[:2];t_l=w_l/w_t-h_l/h_t
            if abs(t_l) <= 0.5:  
                
                gray_large = cv2.cvtColor(large_img, cv2.COLOR_BGR2GRAY)
                res = cv2.matchTemplate(gray_large, gray_template, cv2.TM_CCOEFF_NORMED)

                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                threshold = 0.8

                if max_val >= threshold:                              
                    print(f"[MATCH] {max_val:.2f} | Tỉ lệ khớp: {t_l} | File: {os.path.basename(path)}")
                    return path
            else:
                None        
                
        except:
            None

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

def parse_bounds(bounds_str):
    """Chuyển đổi chuỗi [x1,y1][x2,y2] thành list số nguyên [x1, y1, x2, y2]"""
    return list(map(int, re.findall(r'\d+', bounds_str)))

def analyze_xml(file_path):
    # Đọc file XML
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    slots = []

    # Tìm các node là ô chọn ảnh/video
    # Dựa vào file của bạn, các ô này có resource-id chứa 'my2'
    for node in root.findall(".//node[@resource-id='com.ss.android.ugc.trill:id/my2']"):
        # Lấy node cha của ImageView (thường là FrameLayout bao quanh ô đó)
        # Trong XML này, node cha chứa bounds thực của ô
        parent = root.find(f".//node[@index='{node.get('index')}']/..") 
        
        bounds_str = node.get('bounds')
        if bounds_str:
            coords = parse_bounds(bounds_str)
            slots.append({
                'resource_id': node.get('resource-id'),
                'coords': coords, # [x1, y1, x2, y2]
                'width': coords[2] - coords[0],
                'height': coords[3] - coords[1]
            })

    # Sắp xếp các ô theo tọa độ Y (hàng) rồi đến X (cột)
    slots.sort(key=lambda s: (s['coords'][1], s['coords'][0]))
    
    return slots

def send_key_vietnamese(text):
    d = u2.connect() 

    # Click vào ô nhập liệu (ví dụ ô tìm kiếm hoặc tin nhắn)
    # d(focused=True).click()

    # Gõ tiếng Việt trực tiếp
    d.set_fastinput_ime(True) # Kích hoạt bàn phím hỗ trợ gõ nhanh
    d.clear_text()            # Xóa chữ cũ (nếu cần)
    d.send_keys(text)
    d.set_fastinput_ime(False) # Trả về bàn phím cũ sau khi xong    

def clear_folder(dir_path):
    if os.path.exists(dir_path):
        shutil.rmtree(dir_path)    
# Ví dụ: Liệt kê thiết bị
content_text='Video số 1 '
#run_adb_command('adb shell input keyevent 26')
run_adb_command('adb shell am start -a android.intent.action.VIEW -d "https://www.tiktok.com/"')
time.sleep(5)
get_android_data()
json_output = xml_to_json('view.xml')
create_folder('image');get_android_data();draw_elements()
x1,y1,x2,y2=(((defind_similar_possision('sample\\upload_video_icon.png','image')).replace('image\\cropped_sample_','')).replace('.png','')).split('_')
clear_folder('image')
run_adb_command(f'adb shell input tap {(int(x1)+int(x2))/2} {(int(y1)+int(y2))/2}')
time.sleep(10)
get_android_data();json_output = json.loads(xml_to_json('view.xml'))
posision_located=([element['bounds'] for element in (json_output) if element['resource-id']=='com.ss.android.ugc.trill:id/kz2'][0]).split(']')
x1,y1= (((posision_located[0])[1:99]).split(','))
x2,y2= (((posision_located[1])[1:99]).split(','))
run_adb_command(f'adb shell input tap {(int(x1)+int(x2))/2} {(int(y1)+int(y2))/2}')
time.sleep(3)
#Nhấn vô video đầu tiên kaka
get_android_data();json_output = json.loads(xml_to_json('view.xml'))
slots_list = analyze_xml('view.xml')
for i, s in enumerate(slots_list):
    if i ==0:
        x1,y1,x2,y2=(s['coords'])
        break
run_adb_command(f'adb shell input tap {(int(x1)+int(x2))/2} {(int(y1)+int(y2))/2}')
time.sleep(3)
create_folder('image');get_android_data();draw_elements();
x1,y1,x2,y2=(find_possition('Tiếp'));clear_folder('image')
run_adb_command(f'adb shell input tap {int((int(x1)+int(x2))/2)} {int((int(y1)+int(y2))/2)}')
time.sleep(5)
run_adb_command(f'adb shell input tap {int((int(x1)+int(x2))/2)} {int((int(y1)+int(y2))/2)}')
time.sleep(5)
get_android_data();json_output = json.loads(xml_to_json('view.xml'))
posision_located=([element['bounds'] for element in (json_output) if element['text']=='Thêm mô tả...'][0]).split(']')
x1,y1= (((posision_located[0])[1:99]).split(','))
x2,y2= (((posision_located[1])[1:99]).split(','))
run_adb_command(f'adb shell input tap {int((int(x1)+int(x2))/2)} {int((int(y1)+int(y2))/2)}')
#time.sleep(3)
send_key_vietnamese(content_text)
run_adb_command(f'adb shell input tap {int((int(x1)+int(x2))/2)} {int((int(y1)+int(y2))/2)}')
time.sleep(3)
get_android_data();json_output = json.loads(xml_to_json('view.xml'))
posision_located=([element['bounds'] for element in (json_output) if element['text']=='Đăng'][0]).split(']')
x1,y1= (((posision_located[0])[1:99]).split(','))
x2,y2= (((posision_located[1])[1:99]).split(','))
run_adb_command(f'adb shell input tap {int((int(x1)+int(x2))/2)} {int((int(y1)+int(y2))/2)}')