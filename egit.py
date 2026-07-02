import cv2
import numpy as np
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base_path, relative_path))

def model_egit():
    xml_name = 'haarcascade_frontalface_default.xml'

    local_xml_path = os.path.join(os.getcwd(), xml_name)
    exe_xml_path = resource_path(xml_name)
    
    if os.path.exists(local_xml_path):
        xml_path = local_xml_path
    elif os.path.exists(exe_xml_path):
        xml_path = exe_xml_path
    else:
        xml_path = cv2.data.haarcascades + xml_name

    yuz_bulucu = cv2.CascadeClassifier(xml_path)
    
    if yuz_bulucu.empty():
        yuz_bulucu = cv2.CascadeClassifier(cv2.data.haarcascades + xml_name)

    veri_klasoru = "sahip_yuzu"
    if not os.path.exists(veri_klasoru) or len(os.listdir(veri_klasoru)) == 0:
        print("[HATA]: Eğitim için yüz verisi bulunamadı! Önce kayıt yapılmalı.")
        return False

    yuzler = []
    ids = []

    print("[Zorvian AI]: Yüz verileri analize alınıyor...")
    for dosya in os.listdir(veri_klasoru):
        if dosya.endswith(".jpg") or dosya.endswith(".png"):
            yol = os.path.join(veri_klasoru, dosya)
            resim = cv2.imread(yol, cv2.IMREAD_GRAYSCALE)
            
            if resim is not None:
                yuzler.append(resim)
                ids.append(1)  # Sahip ID: 1

    if len(yuzler) == 0:
        print("[HATA]: İşlenecek geçerli resim bulunamadı.")
        return False

    taniyici = cv2.face.LBPHFaceRecognizer_create()
    taniyici.train(yuzler, np.array(ids))
    
    taniyici.write("egitim.yml")
    print("[Zorvian AI]: Yapay zeka modeli başarıyla eğitildi ve 'egitim.yml' kaydedildi.")
    return True

if __name__ == "__main__":
    model_egit()