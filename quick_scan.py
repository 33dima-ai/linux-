import os
import glob
import subprocess
import tkinter as tk
from tkinter import messagebox
from PIL import Image

SCAN_DIR = os.path.expanduser("~/Временные_сканы")
os.makedirs(SCAN_DIR, exist_ok=True)

class QuickScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Быстрый сканер")
        self.root.geometry("360x280")
        self.root.resizable(False, False)
        self.counter = 1
        self.pdf_pages = []

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.label = tk.Label(root, text="Готов к сканированию", font=("Arial", 11, "bold"))
        self.label.pack(pady=10)

        settings_frame = tk.Frame(root)
        settings_frame.pack(pady=5)

        self.mode_var = tk.StringVar(value="Color")
        tk.Radiobutton(settings_frame, text="Цветной", variable=self.mode_var, value="Color").grid(row=0, column=0, padx=5)
        tk.Radiobutton(settings_frame, text="Ч/Б (Текст)", variable=self.mode_var, value="Gray").grid(row=0, column=1, padx=5)

        self.dpi_var = tk.StringVar(value="300")
        tk.Radiobutton(settings_frame, text="150 DPI", variable=self.dpi_var, value="150").grid(row=1, column=0, padx=5)
        tk.Radiobutton(settings_frame, text="300 DPI", variable=self.dpi_var, value="300").grid(row=1, column=1, padx=5)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        self.btn_jpg = tk.Button(
            btn_frame, text="Скан в JPEG", width=14, height=2,
            bg="#e1f5fe", command=self.scan_jpg
        )
        self.btn_jpg.grid(row=0, column=0, padx=5)

        self.btn_pdf_page = tk.Button(
            btn_frame, text="+ Страница PDF", width=14, height=2,
            bg="#fff9c4", command=self.add_pdf_page
        )
        self.btn_pdf_page.grid(row=0, column=1, padx=5)

        self.btn_save_pdf = tk.Button(
            root, text="Сохранить PDF (0 стр.)", width=30,
            bg="#c8e6c9", state=tk.DISABLED, command=self.save_pdf
        )
        self.btn_save_pdf.pack(pady=5)

        self.btn_open = tk.Button(
            root, text="Открыть папку со сканами", command=self.open_folder
        )
        self.btn_open.pack(pady=5)

    def _capture_image(self):
        self.label.config(text="Идет сканирование...", fg="blue")
        self.root.update()

        temp_pnm = os.path.join(SCAN_DIR, "temp_raw.pnm")
        dpi = self.dpi_var.get()
        mode = self.mode_var.get()

        cmd = ["scanimage", "--format=pnm", f"--resolution={dpi}", f"--mode={mode}"]
        with open(temp_pnm, "wb") as f:
            subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, check=True)

        img = Image.open(temp_pnm).convert("RGB")
        if os.path.exists(temp_pnm):
            os.remove(temp_pnm)
        return img

    def scan_jpg(self):
        try:
            img = self._capture_image()
            out_file = os.path.join(SCAN_DIR, f"{self.counter}.jpg")
            img.save(out_file, "JPEG", quality=90)
            self.label.config(text=f"Сохранено: {self.counter}.jpg", fg="green")
            self.counter += 1
        except Exception as e:
            self._handle_error(e)

    def add_pdf_page(self):
        try:
            img = self._capture_image()
            self.pdf_pages.append(img)
            count = len(self.pdf_pages)
            self.btn_save_pdf.config(text=f"Сохранить PDF ({count} стр.)", state=tk.NORMAL)
            self.label.config(text=f"Страница {count} добавлена в буфер", fg="darkorange")
        except Exception as e:
            self._handle_error(e)

    def save_pdf(self):
        if not self.pdf_pages:
            return
        try:
            out_file = os.path.join(SCAN_DIR, f"{self.counter}.pdf")
            dpi = float(self.dpi_var.get())
            self.pdf_pages[0].save(
                out_file, "PDF", resolution=dpi,
                save_all=True, append_images=self.pdf_pages[1:]
            )
            self.label.config(text=f"PDF сохранен: {self.counter}.pdf", fg="green")
            self.counter += 1
            self.pdf_pages.clear()
            self.btn_save_pdf.config(text="Сохранить PDF (0 стр.)", state=tk.DISABLED)
        except Exception as e:
            self._handle_error(e)

    def _handle_error(self, e):
        self.label.config(text="Ошибка!", fg="red")
        msg = e.stderr.decode("utf-8", errors="ignore") if hasattr(e, "stderr") and e.stderr else str(e)
        messagebox.showerror("Ошибка сканера", msg)

    def open_folder(self):
        subprocess.Popen(["xdg-open", SCAN_DIR])

    def on_close(self):
        for f in glob.glob(os.path.join(SCAN_DIR, "*")):
            try:
                os.remove(f)
            except Exception:
                pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = QuickScannerApp(root)
    root.mainloop()
