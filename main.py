import tkinter as tk
import keyboard
import json
import requests
import cv2
import time
import os
import subprocess
import sys
import argparse
import numpy as np
from PIL import Image, ImageTk

if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes
    
    _CreateMutex = ctypes.windll.kernel32.CreateMutexW
    _CreateMutex.argtypes = [wintypes.LPCVOID, wintypes.BOOL, wintypes.LPCWSTR]
    _CreateMutex.restype = wintypes.HANDLE
    
    _GetLastError = ctypes.windll.kernel32.GetLastError
    _GetLastError.restype = wintypes.DWORD
    
    ERROR_ALREADY_EXISTS = 183
    
    mutex_handle = _CreateMutex(None, False, "Global\\ZorvianGuard_SingleInstance_Mutex")
    last_error = _GetLastError()
    
    if last_error == ERROR_ALREADY_EXISTS:
        sys.exit(0)

class ZorvianGuard:
    def __init__(self, klasor_id):
        if getattr(sys, 'frozen', False):
            self.project_dir = os.path.dirname(sys.executable)
        else:
            self.project_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(self.project_dir)

        config_path = os.path.join(self.project_dir, "config.json")
        try:
            with open(config_path, "r", encoding="utf-8") as file:
                self.config = json.load(file)
        except Exception:
            sys.exit(1)

        self.remaining_attempts = 5  
        self.notification_sent = False
        self.last_message_id = 0
        self.camera_active = False  

        self.tg_token = self.config.get("TELEGRAM_TOKEN", "").replace(" ", "").strip()
        self.tg_chat_id = self.config.get("CHAT_ID", "").replace(" ", "").strip()
        self.master_password = self.config.get("MASTER_PASSWORD", "1234")

        self.folder_map = self.config.get("KLASOR_HARITASI", [])
        try:
            self.selected_folder_name = self.folder_map[klasor_id]
        except IndexError:
            self.selected_folder_name = "Zorvian_Vault"

        self.vault_path = os.path.abspath(os.path.join(self.project_dir, self.selected_folder_name))
        if not os.path.exists(self.vault_path):
            try: os.makedirs(self.vault_path)
            except: pass

        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        model_path = os.path.join(self.project_dir, "egitim.yml")
        if os.path.exists(model_path):
            self.recognizer.read(model_path)
            self.biometrics_enabled = True
        else:
            self.biometrics_enabled = False

        self.lock_vault()

        self.root = tk.Tk()
        self.root.title("Zorvian Guard - Security Access")
        self.root.geometry("550x450")
        self.root.configure(bg="black")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)
        
        self.root.protocol("WM_DELETE_WINDOW", self.terminate_session)
        self.root.focus_force()
        self.root.grab_set()

        self.main_container = tk.Frame(self.root, bg="black")
        self.main_container.pack(expand=True)

        self.status_label = tk.Label(
            self.main_container, 
            text=f"🔒 ZORVIAN VAULT\nEnter Password\nRemaining Attempts: {self.remaining_attempts}", 
            font=("Arial", 16, "bold"), 
            fg="#00ffcc", 
            bg="black",
            justify="center"
        )
        self.status_label.pack(pady=20)
        
        self.password_entry = tk.Entry(self.main_container, show="*", font=("Arial", 18), justify="center", bg="#1c1c1c", fg="white", insertbackground="white", bd=1, relief="solid")
        self.password_entry.pack(pady=10)
        self.password_entry.bind("<Return>", self.verify_credentials)
        self.password_entry.focus_set()
        
        self.toggle_panel = tk.Frame(self.main_container, bg="#222222", bd=1, relief="solid", padx=4, pady=4)
        
        self.btn_cam_on = tk.Label(self.toggle_panel, text="CAM ON", font=("Arial", 10, "bold"), bg="#2b2b2b", fg="#555555", width=12, pady=8, cursor="hand2")
        self.btn_cam_on.pack(side="left", padx=2)
        
        self.btn_cam_off = tk.Label(self.toggle_panel, text="CAM OFF", font=("Arial", 10, "bold"), bg="#FF3333", fg="black", width=12, pady=8, cursor="hand2")
        self.btn_cam_off.pack(side="right", padx=2)
        
        self.btn_cam_on.bind("<Button-1>", lambda e: self.toggle_camera_state(True))
        self.btn_cam_off.bind("<Button-1>", lambda e: self.toggle_camera_state(False))

        if self.biometrics_enabled:
            self.toggle_panel.pack(pady=20)
        
        self.last_message_id = self.flush_telegram_updates()

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.cam_w = 350  
        self.cam_h = 250  
        self.cam_x = int((self.screen_w - self.cam_w) / 2)
        self.cam_y = int((self.screen_h - self.cam_h) / 2) - 100 
        
        self.consecutive_success_frames = 0
        self.required_frames = 6  

        self.root.mainloop()

    def terminate_session(self):
        sys.exit(0)

    def toggle_camera_state(self, activate):
        if self.notification_sent: return

        if activate and not self.camera_active:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                self.camera_active = True
                self.btn_cam_on.config(bg="#00FF66", fg="black")     
                self.btn_cam_off.config(bg="#2b2b2b", fg="#555555") 
                self.consecutive_success_frames = 0
                self.execute_biometric_scan()
                
        elif not activate and self.camera_active:
            self.camera_active = False
            self.btn_cam_on.config(bg="#2b2b2b", fg="#555555")    
            self.btn_cam_off.config(bg="#FF3333", fg="black")   
            cv2.destroyAllWindows()
            if hasattr(self, 'cap') and self.cap.isOpened():
                self.cap.release()

    def execute_biometric_scan(self):
        if not self.camera_active or self.notification_sent: 
            return 

        if self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                display_frame = cv2.resize(frame, (self.cam_w, self.cam_h))
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)
                
                faces = self.face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(70, 70))
                
                face_detected_in_frame = False

                for (x, y, w, h) in faces:
                    face_detected_in_frame = True
                    roi_gray = gray[y:y+h, x:x+w]
                    
                    label, confidence = self.recognizer.predict(roi_gray)
                    
                    nx = int(x * (self.cam_w / frame.shape[1]))
                    ny = int(y * (self.cam_h / frame.shape[0]))
                    nw = int(w * (self.cam_w / frame.shape[1]))
                    nh = int(h * (self.cam_h / frame.shape[0]))
                    
                    if label == 1 and confidence < 52:
                        
                        laplacian_var = cv2.Laplacian(roi_gray, cv2.CV_64F).var()
                        
                        if 35 < laplacian_var < 450:
                            self.consecutive_success_frames += 1
                            cv2.rectangle(display_frame, (nx, ny), (nx+nw, ny+nh), (0, 255, 0), 2)
                            cv2.putText(display_frame, f"DOGRULANIYOR... %{int((self.consecutive_success_frames/self.required_frames)*100)}", 
                                        (nx, ny-10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
                            
                            if self.consecutive_success_frames >= self.required_frames:
                                self.grant_access()
                                return
                        else:
                            self.consecutive_success_frames = max(0, self.consecutive_success_frames - 1)
                            cv2.rectangle(display_frame, (nx, ny), (nx+nw, ny+nh), (0, 0, 255), 2)
                            cv2.putText(display_frame, "⚠️ FOTOGRAF / EKRAN TESPIT EDILDI", (nx, ny-10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
                    else:
                        self.consecutive_success_frames = 0
                        cv2.rectangle(display_frame, (nx, ny), (nx+nw, ny+nh), (0, 0, 255), 2)
                        cv2.putText(display_frame, "YABANCI KULLANICI", (nx, ny-10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)

                if not face_detected_in_frame:
                    self.consecutive_success_frames = 0

                cv2.imshow("Zorvian AI - Scan Engine", display_frame)
                cv2.moveWindow("Zorvian AI - Scan Engine", self.cam_x, self.cam_y)
                cv2.setWindowProperty("Zorvian AI - Scan Engine", cv2.WND_PROP_TOPMOST, 1)
                cv2.waitKey(1)
            
            self.root.after(20, self.execute_biometric_scan)

    def enforce_input_block(self):
        try:
            for i in range(150):
                try: keyboard.block_key(i)
                except: pass
            keyboard.block_key("windows")
            keyboard.block_key("alt")
            keyboard.block_key("tab")
            keyboard.block_key("f4")
            keyboard.block_key("esc")
        except: pass

    def release_input_block(self):
        try: keyboard.unhook_all()
        except: pass

    def lock_vault(self):
        if os.path.exists(self.vault_path):
            subprocess.run(f'takeown /f "{self.vault_path}" /r /d y', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(f'icacls "{self.vault_path}" /inheritance:r /deny Everyone:(OI)(CI)(F)', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(f'attrib +h +s +r "{self.vault_path}"', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def grant_access(self):
        self.release_input_block()
        if os.path.exists(self.vault_path):
            subprocess.run(f'attrib -h -s -r "{self.vault_path}"', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(f'icacls "{self.vault_path}" /remove:d Everyone', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(f'icacls "{self.vault_path}" /grant %username%:(OI)(CI)(F)', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.startfile(self.vault_path)
            
        self.camera_active = False
        cv2.destroyAllWindows()
        if hasattr(self, 'cap') and self.cap.isOpened(): self.cap.release()
        self.root.destroy()
        sys.exit()

    def flush_telegram_updates(self):
        if not self.tg_token: return 0
        url = f"https://api.telegram.org/bot{self.tg_token}/getUpdates"
        try:
            response = requests.get(url).json()
            if response["ok"] and response["result"]:
                return response["result"][-1]["message"]["message_id"]
        except: pass
        return 0

    def listen_remote_commands(self):
        if not self.tg_token: return
        url = f"https://api.telegram.org/bot{self.tg_token}/getUpdates"
        try:
            response = requests.get(url).json()
            if response["ok"] and response["result"]:
                latest_msg = response["result"][-1]
                text = latest_msg["message"]["text"].lower()
                msg_id = latest_msg["message"]["message_id"]
                
                if msg_id > self.last_message_id:
                    self.last_message_id = msg_id
                    
                    if text in ["/bypass", "/unlock", "bypass", "unlock"]:
                        self.grant_access()
                        return
                    elif text in ["/terminate", "/shutdown", "terminate", "shutdown"]:
                        os.system("shutdown /s /t 5")
                        return
        except: pass
        self.root.after(2000, self.listen_remote_commands)

    def dispatch_security_alert(self):
        if not self.tg_token or not self.tg_chat_id: return
        camera = cv2.VideoCapture(0)
        for _ in range(5): camera.read() 
        ret, frame = camera.read()
        if ret:
            frame = cv2.flip(frame, 1)
            img_path = os.path.join(self.project_dir, "security_incident.jpg")
            cv2.imwrite(img_path, frame)
            
            caption = (
                f"⚠️ [SECURITY ALERT] UNAUTHORIZED SYSTEM ACCESS INITIALIZED\n\n"
                f"Target: {self.selected_folder_name}\n"
                f"Remote Commands:\n"
                f"Unlock: /unlock\n"
                f"Shutdown: /shutdown"
            )
            
            url = f"https://api.telegram.org/bot{self.tg_token}/sendPhoto"
            with open(img_path, "rb") as photo:
                payload = {"chat_id": self.tg_chat_id, "caption": caption}
                requests.post(url, data=payload, files={"photo": photo})
        camera.release()

    def verify_credentials(self, event=None):
        if self.notification_sent: return

        input_password = self.password_entry.get()
        
        if input_password == self.master_password:
            self.grant_access()
        else:
            self.remaining_attempts -= 1
            self.password_entry.delete(0, tk.END)
            
            if self.remaining_attempts > 0:
                self.status_label.config(text=f"Authentication Failure\nRemaining Attempts: {self.remaining_attempts}", fg="red")
            else:
                self.notification_sent = True
                self.camera_active = False
                
                self.status_label.config(text="TERMINAL LOCKED\nIncident Report Transmitted", fg="red")
                self.password_entry.pack_forget()
                self.toggle_panel.pack_forget()
                
                self.enforce_input_block()
                cv2.destroyAllWindows()
                
                self.lock_vault()
                self.dispatch_security_alert()
                self.listen_remote_commands()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--id', type=int, default=0)
    args = parser.parse_args()
    
    ZorvianGuard(klasor_id=args.id)