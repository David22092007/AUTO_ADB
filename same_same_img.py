import cv2
import numpy as np
from glob import glob
import os

# 1. Load ảnh mẫu và tính tỉ lệ khung hình mẫu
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
            print (path)
            large_img = cv2.imread(path)
            if large_img is None: continue
            
            h_l, w_l = large_img.shape[:2];t_l=abs(w_l/w_t-h_l/h_t)
            print (t_l)
            if t_l <= 0.5:  
                
                gray_large = cv2.cvtColor(large_img, cv2.COLOR_BGR2GRAY)
                res = cv2.matchTemplate(gray_large, gray_template, cv2.TM_CCOEFF_NORMED)

                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                threshold = 0.8

                if max_val >= threshold:                              
                    print(f"[MATCH] {max_val:.2f} | Tỉ lệ khớp: {t_l} | File: {os.path.basename(path)}")
                    cv2.imshow('Anh Lon', gray_large)
                    cv2.imshow('Anh Mau', gray_template)
                    cv2.waitKey()
                    cv2.destroyAllWindows()
                    #return path
            else:
                None        
                
        except:
            None
input_fill_path='sample/upload_video_icon.png';path_of_list_image='image'            
print (defind_similar_possision(input_fill_path,path_of_list_image))            