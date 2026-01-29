import xml.etree.ElementTree as ET
import re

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
    for node in root.findall(".//node[@resource-id='com.ss.android.ugc.trill:id/mzz']"):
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
    print (slots)
    return slots

# Thực thi
slots_list = analyze_xml('view.xml')

#print(f"Tìm thấy {len(slots_list)} ô slot.")
for i, s in enumerate(slots_list):
    if i ==0:
        x1,y1,x2,y2=((s['coords']))
        print (x1,y1,x2,y2)
        
         