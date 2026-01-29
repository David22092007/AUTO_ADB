import matplotlib.pyplot as plt
from PIL import Image
from vietocr.tool.predictor import Predictor
from vietocr.tool.config import Cfg
from glob import glob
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
                return [(x1+x2)/2,(y1+y2)/2]
        except:
            None        
print (find_possition('Tiếp'))            