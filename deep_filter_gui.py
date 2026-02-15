import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
import configparser

class DeepFilterGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Deep Filter GUI")
        self.config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")
        self.config = configparser.ConfigParser()
        self._ensure_config()
        self.exe_path = self.config.get("Settings", "exe_path", fallback="S:/programs/deep-filter-0.5.6-x86_64-pc-windows-msvc.exe")
        self.files = []
        self.model_path = ""
        self.output_dir = "out"
        self._setup_style()
        self.create_widgets()

    def _setup_style(self):
        style = ttk.Style()
        self.root.configure(bg="#000000")
        style.theme_use('clam')
        style.configure("TLabel", background="#000000", foreground="#ff2222")
        style.configure("TButton", background="#000000", foreground="#ff2222", bordercolor="#ff2222", focusthickness=3, focuscolor="#ff2222")
        style.configure("TCheckbutton", background="#000000", foreground="#ff2222")
        style.configure("TEntry", fieldbackground="#000000", foreground="#ff2222", bordercolor="#ff2222")
        style.configure("TFrame", background="#000000")
        style.configure("TSpinbox", background="#000000", foreground="#ff2222")


    def _ensure_config(self):
        if not os.path.exists(self.config_path):
            self.config["Settings"] = {"exe_path": "S:/programs/deep-filter-0.5.6-x86_64-pc-windows-msvc.exe"}
            with open(self.config_path, "w") as f:
                self.config.write(f)
        else:
            self.config.read(self.config_path)


    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        # Main frame
        self.main_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.main_frame, text="Main")

        # File selection
        ttk.Label(self.main_frame, text="Input Files:").grid(row=0, column=0, sticky="w")
        self.file_listbox = tk.Listbox(self.main_frame, width=50, bg="#000000", fg="#ff2222", highlightbackground="#ff2222", selectbackground="#330000", selectforeground="#ff2222")
        self.file_listbox.grid(row=1, column=0, columnspan=3)
        ttk.Button(self.main_frame, text="Add Files", command=self.add_files).grid(row=2, column=0)
        ttk.Button(self.main_frame, text="Remove Selected", command=self.remove_selected).grid(row=2, column=1)

        # Model selection
        ttk.Label(self.main_frame, text="Model Path:").grid(row=3, column=0, sticky="w")
        self.model_entry = ttk.Entry(self.main_frame, width=40)
        self.model_entry.grid(row=3, column=1)
        ttk.Button(self.main_frame, text="Browse", command=self.browse_model).grid(row=3, column=2)

        # Output dir
        ttk.Label(self.main_frame, text="Output Dir:").grid(row=4, column=0, sticky="w")
        self.output_entry = ttk.Entry(self.main_frame, width=40)
        self.output_entry.insert(0, self.output_dir)
        self.output_entry.grid(row=4, column=1)
        ttk.Button(self.main_frame, text="Browse", command=self.browse_output).grid(row=4, column=2)

        # Options
        self.pf_var = tk.BooleanVar()
        ttk.Checkbutton(self.main_frame, text="Enable Post-Filter (--pf)", variable=self.pf_var).grid(row=5, column=0, sticky="w")
        self.pf_beta_var = tk.StringVar(value="0.02")
        ttk.Label(self.main_frame, text="Post-Filter Beta:").grid(row=5, column=1, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.pf_beta_var, width=8).grid(row=5, column=2, sticky="w")

        self.comp_delay_var = tk.BooleanVar()
        ttk.Checkbutton(self.main_frame, text="Compensate Delay (-D)", variable=self.comp_delay_var).grid(row=6, column=0, sticky="w")
        self.atten_lim_var = tk.StringVar(value="100")
        ttk.Label(self.main_frame, text="Atten Lim dB:").grid(row=6, column=1, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.atten_lim_var, width=8).grid(row=6, column=2, sticky="w")

        self.min_db_thresh_var = tk.StringVar(value="-15")
        ttk.Label(self.main_frame, text="Min dB Thresh:").grid(row=7, column=0, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.min_db_thresh_var, width=8).grid(row=7, column=1, sticky="w")
        self.max_db_erb_var = tk.StringVar(value="35")
        ttk.Label(self.main_frame, text="Max dB ERB Thresh:").grid(row=7, column=1, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.max_db_erb_var, width=8).grid(row=7, column=2, sticky="w")
        self.max_db_df_var = tk.StringVar(value="35")
        ttk.Label(self.main_frame, text="Max dB DF Thresh:").grid(row=8, column=0, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.max_db_df_var, width=8).grid(row=8, column=1, sticky="w")
        self.reduce_mask_var = tk.StringVar(value="1")
        ttk.Label(self.main_frame, text="Reduce Mask:").grid(row=8, column=1, sticky="e")
        ttk.Entry(self.main_frame, textvariable=self.reduce_mask_var, width=8).grid(row=8, column=2, sticky="w")

        self.verbose_var = tk.IntVar(value=0)
        ttk.Label(self.main_frame, text="Verbosity (-v)").grid(row=9, column=0, sticky="e")
        spinbox = ttk.Spinbox(self.main_frame, from_=0, to=3, textvariable=self.verbose_var, width=5)
        spinbox.grid(row=9, column=1, sticky="w")
        try:
            spinbox.configure(background="#000000", foreground="#ff2222", insertbackground="#ff2222")
        except:
            # Some ttk themes may not support direct bg/fg config, fallback to tk.Spinbox
            spinbox.destroy()
            spinbox = tk.Spinbox(self.main_frame, from_=0, to=3, textvariable=self.verbose_var, width=5, bg="#000000", fg="#ff2222", insertbackground="#ff2222", highlightbackground="#ff2222", selectbackground="#330000", selectforeground="#ff2222")
            spinbox.grid(row=9, column=1, sticky="w")

        # Run button
        ttk.Button(self.main_frame, text="Run Deep Filter", command=self.run_deep_filter).grid(row=10, column=0, columnspan=3, pady=10)

        # Console output
        ttk.Label(self.main_frame, text="Console Output:").grid(row=11, column=0, sticky="w")
        self.console_text = tk.Text(self.main_frame, height=12, width=70, bg="#000000", fg="#ff2222", insertbackground="#ff2222", highlightbackground="#ff2222")
        self.console_text.grid(row=12, column=0, columnspan=3, sticky="nsew")
        self.console_text.config(state=tk.DISABLED)
        self.main_frame.grid_rowconfigure(12, weight=1)
        self.main_frame.grid_columnconfigure(2, weight=1)

        # Options page
        self.options_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.options_frame, text="Options")
        ttk.Label(self.options_frame, text="Path to deep-filter exe:").grid(row=0, column=0, sticky="w")
        self.exe_entry = ttk.Entry(self.options_frame, width=50)
        self.exe_entry.insert(0, self.exe_path)
        self.exe_entry.grid(row=0, column=1)
        ttk.Button(self.options_frame, text="Browse", command=self.browse_exe).grid(row=0, column=2)
        ttk.Button(self.options_frame, text="Save", command=self.save_exe_path).grid(row=1, column=1, pady=10)
        ttk.Button(self.options_frame, text="Auto Download Latest", command=self.auto_download_deepfilter).grid(row=1, column=2, pady=10)

    def auto_download_deepfilter(self):
        import threading
        def download():
            import urllib.request
            import json
            api_url = "https://api.github.com/repos/Rikorose/DeepFilterNet/releases/latest"
            try:
                self.exe_entry.delete(0, tk.END)
                self.exe_entry.insert(0, "Fetching latest release...")
                with urllib.request.urlopen(api_url) as response:
                    release = json.load(response)
                asset_url = None
                asset_name = None
                for asset in release.get("assets", []):
                    if asset["name"].endswith("-x86_64-pc-windows-msvc.exe"):
                        asset_url = asset["browser_download_url"]
                        asset_name = asset["name"]
                        break
                if not asset_url:
                    raise Exception("Could not find Windows exe in latest release.")
                # Download to the same folder as the currently set exe path, or fallback to script dir
                # Always use the directory of the running script or exe
                if getattr(sys, 'frozen', False):
                    # Running as compiled exe
                    exe_dir = os.path.dirname(sys.executable)
                else:
                    exe_dir = os.path.dirname(os.path.abspath(__file__))
                local_filename = os.path.join(exe_dir, asset_name)
                self.exe_entry.delete(0, tk.END)
                self.exe_entry.insert(0, "Downloading latest...")
                with urllib.request.urlopen(asset_url) as response, open(local_filename, 'wb') as out_file:
                    block_size = 8192
                    while True:
                        chunk = response.read(block_size)
                        if not chunk:
                            break
                        out_file.write(chunk)
                self.exe_entry.delete(0, tk.END)
                self.exe_entry.insert(0, local_filename)
                self.exe_path = local_filename
                self.config.set("Settings", "exe_path", local_filename)
                with open(self.config_path, "w") as f:
                    self.config.write(f)
                messagebox.showinfo("Download Complete", f"Downloaded to {local_filename}")
            except Exception as e:
                self.exe_entry.delete(0, tk.END)
                self.exe_entry.insert(0, self.exe_path)
                messagebox.showerror("Download Failed", f"Could not download:\n{e}")
        threading.Thread(target=download, daemon=True).start()

    def browse_exe(self):
        path = filedialog.askopenfilename(title="Select deep-filter exe", filetypes=[("Executable", "*.exe"), ("All files", "*.*")])
        if path:
            self.exe_entry.delete(0, tk.END)
            self.exe_entry.insert(0, path)

    def save_exe_path(self):
        exe_path = self.exe_entry.get().strip()
        if exe_path:
            self.exe_path = exe_path
            self.config.set("Settings", "exe_path", exe_path)
            with open(self.config_path, "w") as f:
                self.config.write(f)
            messagebox.showinfo("Saved", "Executable path saved to config.ini")
        else:
            messagebox.showerror("Error", "Executable path cannot be empty.")

    def add_files(self):
        files = filedialog.askopenfilenames(
            title="Select input files",
            filetypes=[("WAV files", "*.wav")]
        )
        for f in files:
            if f not in self.files:
                self.files.append(f)
                self.file_listbox.insert(tk.END, f)

    def remove_selected(self):
        selected = list(self.file_listbox.curselection())[::-1]
        for i in selected:
            self.file_listbox.delete(i)
            del self.files[i]

    def browse_model(self):
        path = filedialog.askopenfilename(title="Select model file", filetypes=[("tar.gz files", "*.tar.gz"), ("All files", "*.*")])
        if path:
            self.model_entry.delete(0, tk.END)
            self.model_entry.insert(0, path)

    def browse_output(self):
        path = filedialog.askdirectory(title="Select output directory")
        if path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, path)

    def run_deep_filter(self):
        if not self.files:
            messagebox.showerror("Error", "No input files selected.")
            return
        model = self.model_entry.get().strip()
        if not model:
            messagebox.showerror("Error", "Model path is required.")
            return
        output_dir = self.output_entry.get().strip() or "out"
        cmd = [self.exe_path]
        cmd += ["-m", model]
        if self.pf_var.get():
            cmd.append("--pf")
            if self.pf_beta_var.get():
                cmd += ["--pf-beta", self.pf_beta_var.get()]
        if self.comp_delay_var.get():
            cmd.append("-D")
        if self.atten_lim_var.get():
            cmd += ["-a", self.atten_lim_var.get()]
        if self.min_db_thresh_var.get():
            cmd += ["--min-db-thresh", self.min_db_thresh_var.get()]
        if self.max_db_erb_var.get():
            cmd += ["--max-db-erb-thresh", self.max_db_erb_var.get()]
        if self.max_db_df_var.get():
            cmd += ["--max-db-df-thresh", self.max_db_df_var.get()]
        if self.reduce_mask_var.get():
            cmd += ["--reduce-mask", self.reduce_mask_var.get()]
        v = self.verbose_var.get()
        if v > 0:
            cmd += ["-v" * v]
        cmd += ["-o", output_dir]
        cmd += self.files
        self.console_text.config(state=tk.NORMAL)
        self.console_text.delete(1.0, tk.END)
        self.console_text.config(state=tk.DISABLED)
        self._run_subprocess(cmd)

    def _run_subprocess(self, cmd):
        def read_output(proc):
            for line in iter(proc.stdout.readline, b''):
                self.console_text.config(state=tk.NORMAL)
                self.console_text.insert(tk.END, line.decode(errors='replace'))
                self.console_text.see(tk.END)
                self.console_text.config(state=tk.DISABLED)
            proc.stdout.close()
            proc.wait()
            if proc.returncode == 0:
                messagebox.showinfo("Success", "Deep Filter completed successfully.")
            else:
                messagebox.showerror("Error", f"Deep Filter failed with code {proc.returncode}")

        import threading
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
            threading.Thread(target=read_output, args=(proc,), daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start process:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DeepFilterGUI(root)
    root.mainloop()
