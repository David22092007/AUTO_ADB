import xml.etree.ElementTree as ET
import os
import shutil 
import cv2,json
import re
from PIL import Image
import matplotlib.pyplot as plt
from PIL import Image
from vietocr.tool.predictor import Predictor
from vietocr.tool.config import Cfg
from glob import glob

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
                print (img_path)
                x1,y1,x2,y2=((img_path.replace('image\cropped_sample_','')).replace('.png','')).split('_')
                return x1,y1,x2,y2
        except:
            None    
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
def clear_folder(dir_path):
    if os.path.exists(dir_path):
        shutil.rmtree(dir_path)

if __name__ == "__main__":
    get_android_data();json_output = json.loads(xml_to_json('view.xml'))
    posision_located=([element['bounds'] for element in (json_output) if element['resource-id']=='com.ss.android.ugc.trill:id/mzz'][0]).split(']')
    x1,y1= (((posision_located[0])[1:99]).split(','))
    x2,y2= (((posision_located[1])[1:99]).split(','))     
    print (x1,x2)
    exit()
    create_folder('image')
    get_android_data()
    draw_elements()
    print (find_possition('Tiếp'))
    #clear_folder('image')
