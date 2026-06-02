import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import threading
import sys
import shutil
from PIL import Image

import shutil

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Py2ExeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Python Colors
        self.py_blue = "#3776AB"
        self.py_yellow = "#FFD43B"

        self.title("Py2Exe Converter")
        self.geometry("600x450")
        ctk.set_appearance_mode("dark")
        
        # Background Logo (Faded)
        try:
            bg_image_path = resource_path("bg_logo.png")
            if os.path.exists(bg_image_path):
                bg_image = Image.open(bg_image_path)
                self.bg_photo = ctk.CTkImage(light_image=bg_image, dark_image=bg_image, size=(350, 350))
                self.bg_label = ctk.CTkLabel(self, image=self.bg_photo, text="")
                self.bg_label.place(relx=0.5, rely=0.5, anchor="center")
        except Exception as e:
            print(f"Bg Load Error: {e}")

        # Title
        self.label = ctk.CTkLabel(self, text="Python to EXE Converter", font=("Roboto", 28, "bold"), text_color=self.py_yellow, bg_color="transparent")
        self.label.pack(pady=(30, 20))

        # File Selection
        self.file_frame = ctk.CTkFrame(self, border_color=self.py_blue, border_width=1, fg_color="transparent")
        self.file_frame.pack(pady=10, padx=30, fill="x")
        
        self.file_entry = ctk.CTkEntry(self.file_frame, placeholder_text="Select Python File (.py, .pyw)", border_color=self.py_blue)
        self.file_entry.pack(side="left", padx=10, pady=10, expand=True, fill="x")
        
        self.file_button = ctk.CTkButton(self.file_frame, text="Browse", command=self.browse_file, width=80, fg_color=self.py_blue, hover_color="#2b5a82")
        self.file_button.pack(side="right", padx=10)

        # Icon Selection
        self.icon_frame = ctk.CTkFrame(self, border_color=self.py_blue, border_width=1, fg_color="transparent")
        self.icon_frame.pack(pady=10, padx=30, fill="x")
        
        self.icon_entry = ctk.CTkEntry(self.icon_frame, placeholder_text="Select Icon (Optional: .ico, .exe)", border_color=self.py_blue)
        self.icon_entry.pack(side="left", padx=10, pady=10, expand=True, fill="x")
        
        self.icon_button = ctk.CTkButton(self.icon_frame, text="Browse", command=self.browse_icon, width=80, fg_color=self.py_blue, hover_color="#2b5a82")
        self.icon_button.pack(side="right", padx=10)

        # Options
        self.options_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.options_frame.pack(pady=15, padx=30, fill="x")

        self.onefile_var = tk.BooleanVar(value=True)
        self.onefile_check = ctk.CTkCheckBox(self.options_frame, text="One File", variable=self.onefile_var, fg_color=self.py_blue, hover_color=self.py_yellow, bg_color="transparent")
        self.onefile_check.pack(side="left", padx=20, pady=5)

        self.windowed_var = tk.BooleanVar(value=True)
        self.windowed_check = ctk.CTkCheckBox(self.options_frame, text="Windowed (Hide Console)", variable=self.windowed_var, fg_color=self.py_blue, hover_color=self.py_yellow, bg_color="transparent")
        self.windowed_check.pack(side="left", padx=20, pady=5)

        self.cleanup_var = tk.BooleanVar(value=True)
        self.cleanup_check = ctk.CTkCheckBox(self.options_frame, text="Auto Cleanup", variable=self.cleanup_var, fg_color=self.py_blue, hover_color=self.py_yellow, bg_color="transparent")
        self.cleanup_check.pack(side="left", padx=20, pady=5)

        # Convert Button
        self.convert_button = ctk.CTkButton(self, text="Convert to EXE", command=self.start_conversion, height=50, font=("Roboto", 18, "bold"), fg_color=self.py_yellow, text_color="#1e1e1e", hover_color="#e6bf35")
        self.convert_button.pack(pady=(20, 10))

        # Status
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="white", bg_color="transparent", font=("Roboto", 12))
        self.status_label.pack(pady=0)

    def browse_file(self):
        file = filedialog.askopenfilename(filetypes=[("Python Files", "*.py *.pyw")])
        if file:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, file)

    def browse_icon(self):
        file = filedialog.askopenfilename(filetypes=[("Icon Files", "*.ico *.exe")])
        if file:
            self.icon_entry.delete(0, tk.END)
            self.icon_entry.insert(0, file)

    def start_conversion(self):
        source = self.file_entry.get()
        if not source:
            messagebox.showerror("Error", "Please select a Python file.")
            return

        self.convert_button.configure(state="disabled", text="Converting...")
        self.status_label.configure(text="Processing... Please wait.", text_color="yellow")
        
        # Run in thread to keep GUI responsive
        thread = threading.Thread(target=self.convert)
        thread.start()

    def convert(self):
        source = self.file_entry.get()
        icon = self.icon_entry.get()
        onefile = self.onefile_var.get()
        windowed = self.windowed_var.get()
        do_cleanup = self.cleanup_var.get()

        source_dir = os.path.dirname(source)
        source_name = os.path.splitext(os.path.basename(source))[0]

        # Build command
        cmd = ["pyinstaller", "--distpath", source_dir]
        
        if onefile:
            cmd.append("--onefile")
        if windowed:
            cmd.append("--windowed")
        if icon:
            cmd.extend(["--icon", icon])
        
        cmd.append(source)

        try:
            # Run pyinstaller
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            # Cleanup temporary files if enabled
            if do_cleanup:
                build_dir = os.path.join(os.getcwd(), "build")
                spec_file = os.path.join(os.getcwd(), f"{source_name}.spec")
                
                if os.path.exists(build_dir):
                    shutil.rmtree(build_dir)
                if os.path.exists(spec_file):
                    os.remove(spec_file)

            self.after(0, lambda: self.finish_conversion(True, "Conversion Successful!"))
        except subprocess.CalledProcessError as e:
            self.after(0, lambda: self.finish_conversion(False, f"Error: {e.stderr}"))
        except Exception as e:
            self.after(0, lambda: self.finish_conversion(False, str(e)))

    def finish_conversion(self, success, message):
        self.convert_button.configure(state="normal", text="Convert to EXE")
        if success:
            self.status_label.configure(text=message, text_color="green")
            messagebox.showinfo("Success", "EXE created successfully in the same folder!")
        else:
            self.status_label.configure(text="Conversion Failed", text_color="red")
            messagebox.showerror("Error", message)

if __name__ == "__main__":
    app = Py2ExeApp()
    app.mainloop()
