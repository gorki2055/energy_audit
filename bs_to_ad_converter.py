import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import nepali_datetime
import os
import threading
from datetime import datetime

class DateConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Nepali (BS) to English (AD) Date Converter")
        self.root.geometry("650x500")
        
        # Modern aesthetics
        self.root.configure(bg="#2c3e50")
        
        # Header
        self.header = tk.Label(root, text="Nepali Date Converter (BS → AD)", 
                              font=("Segoe UI", 18, "bold"), bg="#2c3e50", fg="#ecf0f1", pady=20)
        self.header.pack()
        
        # Instructions
        self.instr = tk.Label(root, text="Select a CSV or Excel file containing a 'Data Time' column.", 
                             font=("Segoe UI", 10), bg="#2c3e50", fg="#bdc3c7")
        self.instr.pack(pady=(0, 10))
        
        # File Selection Frame
        self.file_frame = tk.Frame(root, bg="#34495e", padx=15, pady=15)
        self.file_frame.pack(fill="x", padx=40, pady=10)
        
        self.file_label = tk.Label(self.file_frame, text="No file selected", 
                                  font=("Segoe UI", 10, "italic"), bg="#34495e", fg="#ecf0f1", wraplength=400)
        self.file_label.pack(side="left", expand=True, anchor="w")
        
        self.browse_btn = tk.Button(self.file_frame, text="Browse File", command=self.browse_file,
                                   bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"), 
                                   relief="flat", padx=15, pady=5)
        self.browse_btn.pack(side="right")
        
        # Convert Button
        self.convert_btn = tk.Button(root, text="CONVERT AND SAVE", command=self.start_conversion, 
                                    bg="#27ae60", fg="white", font=("Segoe UI", 12, "bold"), 
                                    state=tk.DISABLED, relief="flat", padx=30, pady=10)
        self.convert_btn.pack(pady=20)
        
        # Log Area
        self.log_frame = tk.Frame(root, bg="#2c3e50")
        self.log_frame.pack(fill="both", expand=True, padx=40, pady=(0, 20))
        
        tk.Label(self.log_frame, text="Activity Log:", font=("Segoe UI", 9), bg="#2c3e50", fg="#95a5a6").pack(anchor="w")
        
        self.log_area = scrolledtext.ScrolledText(self.log_frame, height=8, font=("Consolas", 10), 
                                                bg="#1e272e", fg="#d2dae2", state=tk.DISABLED, borderwidth=0)
        self.log_area.pack(fill="both", expand=True)
        
        self.selected_file = None

    def log(self, message):
        self.log_area.configure(state=tk.NORMAL)
        self.log_area.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n")
        self.log_area.see(tk.END)
        self.log_area.configure(state=tk.DISABLED)

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel/CSV files", "*.xlsx *.xls *.csv")])
        if file_path:
            self.selected_file = file_path
            self.file_label.config(text=os.path.basename(file_path), font=("Segoe UI", 10, "normal"))
            self.convert_btn.config(state=tk.NORMAL)
            self.log(f"Selected file: {os.path.basename(file_path)}")

    def convert_date(self, bs_val):
        if pd.isna(bs_val) or str(bs_val).strip() == "":
            return bs_val
        
        try:
            bs_str = str(bs_val).strip()
            
            # Split date and time
            # Format expected: YYYY-MM-DD HH:MM:SS or YYYY/MM/DD ...
            parts = bs_str.split(' ')
            date_str = parts[0].replace('/', '-')
            time_str = parts[1] if len(parts) > 1 else ""
            
            # Split year, month, day
            date_parts = date_str.split('-')
            if len(date_parts) != 3:
                return bs_val # Return original if format is unexpected
                
            y, m, d = map(int, date_parts)
            
            # Convert using nepali-datetime
            bs_date = nepali_datetime.date(y, m, d)
            ad_date = bs_date.to_datetime_date()
            
            # Format result
            ad_str = ad_date.strftime("%Y-%m-%d")
            if time_str:
                return f"{ad_str} {time_str}"
            return ad_str
            
        except Exception:
            return bs_val # Fallback to original if conversion fails

    def start_conversion(self):
        self.convert_btn.config(state=tk.DISABLED)
        self.browse_btn.config(state=tk.DISABLED)
        threading.Thread(target=self.run_process, daemon=True).start()

    def run_process(self):
        try:
            self.log(f"Starting conversion for {os.path.basename(self.selected_file)}...")
            
            # Read file
            ext = os.path.splitext(self.selected_file)[1].lower()
            if ext == '.csv':
                df = pd.read_csv(self.selected_file)
            else:
                df = pd.read_excel(self.selected_file)
            
            self.log(f"File loaded. Total rows: {len(df)}")
            
            # Identify "Data Time" column
            target_col = None
            for col in df.columns:
                if "data" in col.lower() and "time" in col.lower():
                    target_col = col
                    break
            
            if not target_col:
                self.log("❌ Error: 'Data Time' column not found!")
                messagebox.showerror("Column Error", "Could not find a column containing 'Data Time'. Please check your file.")
                self.reset_gui()
                return

            self.log(f"Processing column: '{target_col}'...")
            
            # Apply conversion
            df[target_col] = df[target_col].apply(self.convert_date)
            
            # Save output
            base, extension = os.path.splitext(self.selected_file)
            output_path = f"{base}_AD_Converted{extension}"
            
            self.log(f"Saving converted file...")
            if extension == '.csv':
                df.to_csv(output_path, index=False)
            else:
                df.to_excel(output_path, index=False)
            
            self.log(f"✅ Success! Saved as: {os.path.basename(output_path)}")
            messagebox.showinfo("Conversion Complete", f"Successfully converted dates to English (AD).\n\nFile saved as:\n{output_path}")
            
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")
            messagebox.showerror("System Error", f"An unexpected error occurred:\n{str(e)}")
        
        self.reset_gui()

    def reset_gui(self):
        self.root.after(0, lambda: self.convert_btn.config(state=tk.NORMAL))
        self.root.after(0, lambda: self.browse_btn.config(state=tk.NORMAL))

if __name__ == "__main__":
    root = tk.Tk()
    # Handle DPI scaling for sharp text on Windows
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
        
    app = DateConverterGUI(root)
    root.mainloop()
