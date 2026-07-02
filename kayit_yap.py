import cv2
import os
import sys
import requests

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base_path, relative_path))

def yuz_verisi_topla():
    xml_name = 'haarcascade_frontalface_default.xml'
    
    local_xml_path = os.path.join(os.getcwd(), xml_name)
    exe_xml_path = resource_path(xml_name)
    
    if not os.path.exists(local_xml_path) and not os.path.exists(exe_xml_path):
        print("[Zorvian AI]: Yüz tanıma modeli bulunamadı, internetten indiriliyor...")
        url = f"https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/{xml_name}"
        try:
            response = requests.get(url, timeout=10)
            with open(local_xml_path, "wb") as f:
                f.write(response.content)
            print("[Zorvian AI]: Model başarıyla indirildi.")
        except Exception as e:
            print(f"[HATA]: Model indirilemedi, OpenCV varsayılanı denenecek: {e}")

    if os.path.exists(local_xml_path):
        xml_path = local_xml_path
    elif os.path.exists(exe_xml_path):
        xml_path = exe_xml_path
    else:
        xml_path = cv2.data.haarcascades + xml_name

    yuz_bulucu = cv2.CascadeClassifier(xml_path)

    if yuz_bulucu.empty():
        yuz_bulucu = cv2.CascadeClassifier(cv2.data.haarcascades + xml_name)

    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("[HATA]: Kamera açılamadı!")
        return

    if not os.path.exists("sahip_yuzu"):
        os.makedirs("sahip_yuzu")
        
    sayac = 0
    print("[Zorvian AI]: Yüz kayıt işlemi başlıyor... Lütfen kameraya bakın.")

    while True:
        kontrol, kare = kamera.read()
        if not kontrol:
            break
            
        gri_kare = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
        yuzler = yuz_bulucu.detectMultiScale(gri_kare, 1.3, 5)
        
        for (x, y, w, h) in yuzler:
            sayac += 1
            yuz_bolgesi = gri_kare[y:y+h, x:x+w]
            dosya_yolu = f"sahip_yuzu/sahip_{sayac}.jpg"
            cv2.imwrite(dosya_yolu, yuz_bolgesi)
            
            cv2.rectangle(kare, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(kare, f"Foto: {sayac}/200", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
        cv2.imshow("Zorvian Guard - Face Registration", kare)
        
        if cv2.waitKey(1) & 0xFF == ord('q') or sayac >= 200:
            break
            
    kamera.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    yuz_verisi_topla()