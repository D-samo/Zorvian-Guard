import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import json
import os
import sys
import traceback

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base_path, relative_path))

def kisayol_olustur(kisayol_adi, hedef_py, calisma_dizini, klasor_no):
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        desktop = shell.SpecialFolders("Desktop")
        shortcut_path = os.path.join(desktop, f"{kisayol_adi}.lnk")
        
        shortcut = shell.CreateShortcut(shortcut_path)
        shortcut.TargetPath = "cmd.exe"
        shortcut.Arguments = f'/c python "{hedef_py}" --id {klasor_no}'
        shortcut.WorkingDirectory = calisma_dizini
        shortcut.IconLocation = "shell32.dll,3"  
        shortcut.WindowStyle = 7  
        shortcut.Save()
        return True
    except Exception:
        return False

class ZorvianInstaller:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Zorvian Guard - Deployment System")
        self.root.geometry("1100x600") 
        self.root.configure(bg="black")
        self.root.resizable(False, False)
        
        self.user_working_dir = os.getcwd()
        self.dynamic_entries = []
        
        tk.Label(self.root, text="Zorvian Guard - Infrastructure Setup", font=("Segoe UI", 22, "bold"), fg="#00e5ff", bg="black").pack(pady=15)
        
        self.layout_container = tk.Frame(self.root, bg="black")
        self.layout_container.pack(fill="both", expand=True, padx=30, pady=10)
        
        self.left_panel = tk.Frame(self.layout_container, bg="black", width=230)
        self.left_panel.pack(side="left", fill="y", padx=10)
        self.left_panel.pack_propagate(False)
        
        tk.Label(self.left_panel, text="Master Password Configuration:", font=("Segoe UI", 10, "bold"), fg="white", bg="black").pack(anchor="w", pady=(20, 5))
        self.ent_pwd = tk.Entry(self.left_panel, font=("Segoe UI", 11), bg="#1e1e1e", fg="#00e5ff", insertbackground="white", bd=0, width=25)
        self.ent_pwd.insert(0, "1234")
        self.ent_pwd.pack(anchor="w", ipady=3)
        
        tk.Label(self.left_panel, text="Telegram Bot Token Secure String:", font=("Segoe UI", 10, "bold"), fg="white", bg="black").pack(anchor="w", pady=(30, 5))
        self.ent_token = tk.Entry(self.left_panel, font=("Segoe UI", 11), bg="#1e1e1e", fg="#00e5ff", insertbackground="white", bd=0, width=25)
        self.ent_token.pack(anchor="w", ipady=3)
        
        self.center_panel = tk.Frame(self.layout_container, bg="black")
        self.center_panel.pack(side="left", expand=True, padx=10)
        
        logo_path = resource_path("ZorvianGuard_Logo.png")
        try:
            from PIL import Image, ImageTk
            img_open = Image.open(logo_path)
            img_resized = img_open.resize((600, 400), Image.Resampling.LANCZOS)
            self.logo_data = ImageTk.PhotoImage(img_resized)
            self.logo_host = tk.Label(self.center_panel, image=self.logo_data, bg="black", bd=0)
            self.logo_host.pack(pady=10)
        except Exception:
            self.logo_host = tk.Label(self.center_panel, text="[Zorvian Guard]", font=("Arial", 24, "bold"), fg="#00e5ff", bg="black")
            self.logo_host.pack(pady=100)

        self.right_panel = tk.Frame(self.layout_container, bg="black", width=230)
        self.right_panel.pack(side="right", fill="y", padx=10)
        self.right_panel.pack_propagate(False)
        
        tk.Label(self.right_panel, text="Target Chat Identifier:", font=("Segoe UI", 10, "bold"), fg="white", bg="black").pack(anchor="w", pady=(20, 5))
        self.ent_chat = tk.Entry(self.right_panel, font=("Segoe UI", 11), bg="#1e1e1e", fg="#00e5ff", insertbackground="white", bd=0, width=25)
        self.ent_chat.pack(anchor="w", ipady=3)
        
        tk.Label(self.right_panel, text="Volume Array Allocation Count:", font=("Segoe UI", 10, "bold"), fg="white", bg="black").pack(anchor="w", pady=(30, 5))
        
        self.count_var = tk.StringVar(value="1")
        self.spin_count = tk.Spinbox(self.right_panel, from_=1, to=5, width=5, textvariable=self.count_var, command=self.synchronize_directory_fields, font=("Segoe UI", 11, "bold"), bg="#1e1e1e", fg="#00e5ff", buttonbackground="#1e1e1e", bd=0)
        self.spin_count.pack(anchor="w")

        self.fields_container = tk.Frame(self.right_panel, bg="black")
        self.fields_container.pack(fill="both", expand=True, pady=10)

        self.bottom_panel = tk.Frame(self.root, bg="black")
        self.bottom_panel.pack(fill="x", side="bottom", padx=40, pady=20)
        
        self.ui_status = tk.Label(self.bottom_panel, text="Initialization Protocol Ready", font=("Segoe UI", 10), fg="#00e5ff", bg="black")
        self.ui_status.pack(anchor="w", pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(self.bottom_panel, orient="horizontal", mode="determinate")
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 20), ipady=2)
        
        self.btn_deploy = tk.Button(
            self.bottom_panel, 
            text="Deploy", 
            font=("Segoe UI", 11, "bold"), 
            bg="#00e5ff", 
            fg="black", 
            activebackground="#00b8cc", 
            activeforeground="black", 
            bd=0, 
            width=14,
            pady=5,
            cursor="hand2",
            command=self.execute_deployment
        )
        self.btn_deploy.pack(side="right")
        
        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure("TProgressbar", thickness=15, background="#00e5ff", troughcolor="#1e1e1e", bordercolor="black", lightcolor="#00e5ff", darkcolor="#00e5ff")
        
        self.synchronize_directory_fields()
        self.root.mainloop()

    def synchronize_directory_fields(self):
        for widget in self.fields_container.winfo_children():
            widget.destroy()
        self.dynamic_entries.clear()
        
        try: target_count = int(self.count_var.get())
        except Exception: target_count = 1
        
        for i in range(target_count):
            row = tk.Frame(self.fields_container, bg="black")
            row.pack(fill="x", pady=2)
            
            lbl = tk.Label(row, text=f"Alias {i+1}:", font=("Segoe UI", 9), fg="#cccccc", bg="black")
            lbl.pack(side="left")
            
            ent = tk.Entry(row, font=("Segoe UI", 9), bg="#1e1e1e", fg="#00e5ff", insertbackground="white", bd=0)
            ent.insert(0, f"Secure_Vault_{i+1}")
            ent.pack(side="right", fill="x", expand=True, padx=(5,0), ipady=2)
            
            self.dynamic_entries.append(ent)

    def execute_script_inline(self, script_name):
        try:
            target_path = resource_path(script_name)
            if not os.path.exists(target_path):
                target_path = os.path.join(self.user_working_dir, script_name)
                
            with open(target_path, "r", encoding="utf-8") as f:
                code_content = f.read()
            
            script_globals = {
                "__name__": "__main__",
                "__file__": target_path
            }
            exec(code_content, script_globals)
            return True
        except Exception as e:
            error_details = traceback.format_exc()
            messagebox.showerror("Execution Error", f"{script_name} çalışırken kritik hata oluştu:\n\n{error_details}")
            return False

    def extract_and_save_script(self, filename):
        source = resource_path(filename)
        destination = os.path.join(self.user_working_dir, filename)
        if os.path.exists(source):
            try:
                with open(source, "r", encoding="utf-8") as src, open(destination, "w", encoding="utf-8") as dest:
                    dest.write(src.read())
            except Exception:
                pass

    def execute_deployment(self):
        pwd = self.ent_pwd.get().strip()
        token = self.ent_token.get().replace(" ", "").strip()
        chat_id = self.ent_chat.get().replace(" ", "").strip()
        allocated_names = [k.get().strip() for k in self.dynamic_entries if k.get().strip()]
        
        if not pwd or not token or not chat_id or not allocated_names:
            messagebox.showerror("Error", "Required parameter fields are empty.")
            return
            
        self.btn_deploy.config(state="disabled")
        
        self.ui_status.config(text="Phase 1/4: Serializing configuration runtime variables...", fg="#ffffff")
        self.progress_bar['value'] = 15
        self.root.update_idletasks()
        
        config_structure = {
            "MASTER_PASSWORD": pwd,
            "TELEGRAM_TOKEN": token,
            "CHAT_ID": chat_id,
            "KLASOR_HARITASI": allocated_names
        }
        
        config_destination = os.path.join(self.user_working_dir, "config.json")
        try:
            with open(config_destination, "w", encoding="utf-8") as f:
                json.dump(config_structure, f, ensure_ascii=False, indent=4)
        except Exception:
            self.btn_deploy.config(state="normal")
            return
            
        self.ui_status.config(text="Phase 2/4: Executing biometric registration sequence...", fg="#00ff66")
        self.progress_bar['value'] = 40
        self.root.update_idletasks()
        
        if not self.execute_script_inline("kayit_yap.py"):
            self.btn_deploy.config(state="normal")
            return

        self.ui_status.config(text="Phase 3/4: Training machine learning analytical model...", fg="#ffaa00")
        self.progress_bar['value'] = 75
        self.root.update_idletasks()
        
        if not self.execute_script_inline("egit.py"):
            self.btn_deploy.config(state="normal")
            return
        
        self.ui_status.config(text="Phase 4/4: Deploying desktop links to system architecture...", fg="#00e5ff")
        self.progress_bar['value'] = 90
        self.root.update_idletasks()
        
        self.extract_and_save_script("main.py")
        
        main_source = os.path.join(self.user_working_dir, "main.py")
        success_counter = 0
        for idx, entry_name in enumerate(allocated_names):
            if kisayol_olustur(entry_name, main_source, self.user_working_dir, idx):
                success_counter += 1
                
        self.progress_bar['value'] = 100
        self.ui_status.config(text="Infrastructure Deployment Successful", fg="#00ff66")
        self.root.update_idletasks()
        
        if success_counter == len(allocated_names):
            messagebox.showinfo("Success", "Zorvian Deployment Framework initialized successfully.")
            self.root.destroy()
        else:
            self.btn_deploy.config(state="normal")

if __name__ == "__main__":
    ZorvianInstaller()