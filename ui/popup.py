import customtkinter as ctk
import pyperclip
from PIL import Image

class PopupResult(ctk.CTkToplevel):
    def __init__(self, master, original_text, translated_text, bbox, languages, current_lang, on_lang_change, target_width=None, font_size=None):
        super().__init__(master)
        
        # Frameless and Topmost
        self.overrideredirect(True) 
        self.attributes("-topmost", True)
        
        # --- Metrics Calculation ---
        # Width: Default to 480 (Tighter ~15%) if no target, or target + small padding
        base_width = target_width if target_width else 450
        self.width = max(base_width + 20, 480) # Minimum 480px
        
        # Font Size
        self.base_font_size = font_size if font_size else 14
        self.base_font_size = max(12, min(self.base_font_size, 24))
        
        # Estimated characters per line (approx)
        chars_per_line = int(self.width / (self.base_font_size * 0.6)) 
        lines = len(translated_text) // chars_per_line + 2
        
        # Height: based on lines + header/footer
        estimated_height = (lines * (self.base_font_size * 1.5)) + 100
        self.height = min(max(estimated_height, 200), 700)
        
        # --- Smart Positioning ---
        # bbox = (x1, y1, x2, y2)
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        
        snip_center_x = bbox[0] + (bbox[2] - bbox[0]) / 2
        screen_center_x = screen_w / 2
        
        x = 0
        y = bbox[1] 
        
        # Logic: If snip is on Left Half -> Pop Right. Else -> Pop Left.
        if snip_center_x < screen_center_x:
            # Snip is on Left -> Popup on Right
            x = bbox[2] + 10
            # Clamp if it goes off right edge
            if x + self.width > screen_w:
                x = screen_w - self.width - 10
        else:
            # Snip is on Right -> Popup on Left
            x = bbox[0] - self.width - 10
            # Clamp if it goes off left edge
            if x < 0:
                x = 10
        
        # Vertical boundary check
        if y + self.height > screen_h:
            y = max(0, bbox[3] - self.height)

        self.geometry(f"{int(self.width)}x{int(self.height)}+{int(x)}+{int(y)}")
        
        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1) # Text area expands
        
        # --- Top Bar ---
        self.frame_top = ctk.CTkFrame(self, height=30, fg_color="transparent")
        self.frame_top.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        # Draggable Grip (Label)
        self.lbl_grip = ctk.CTkLabel(self.frame_top, text="::", cursor="fleur")
        self.lbl_grip.pack(side="left")
        self.lbl_grip.bind("<Button-1>", self.start_move)
        self.lbl_grip.bind("<B1-Motion>", self.do_move)
        
        # Language Dropdown
        self.lang_var = ctk.StringVar(value=current_lang)
        self.combo_lang = ctk.CTkComboBox(self.frame_top, values=languages, variable=self.lang_var, width=150, command=on_lang_change)
        self.combo_lang.pack(side="left", padx=10)
        
        # Close Button
        self.btn_close = ctk.CTkButton(self.frame_top, text="X", width=25, height=25, command=self.close, fg_color="#C0392B", hover_color="#E74C3C")
        self.btn_close.pack(side="right")
        
        # --- Translation Area ---
        self.txt_trans = ctk.CTkTextbox(self, font=("Segoe UI", int(self.base_font_size)))
        self.txt_trans.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.txt_trans.insert("0.0", translated_text)
        
        # --- Bottom Bar ---
        self.frame_bot = ctk.CTkFrame(self, height=30, fg_color="transparent")
        self.frame_bot.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        
        # Original Text (Small Preview)
        preview = original_text.replace("\n", " ")
        if len(preview) > 30: preview = preview[:30] + "..."
        self.lbl_orig = ctk.CTkLabel(self.frame_bot, text=preview, text_color="gray", font=("Segoe UI", 10))
        self.lbl_orig.pack(side="left")
        
        # Copy Button
        self.btn_copy = ctk.CTkButton(self.frame_bot, text="Copy", width=60, height=25, command=lambda: self.copy_text(translated_text))
        self.btn_copy.pack(side="right")

    def copy_text(self, text):
        pyperclip.copy(text)
        self.btn_close.configure(text="Copied!")
        self.after(1000, lambda: self.btn_close.configure(text="X"))

    def close(self):
        self.destroy()

    # Dragging logic
    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.winfo_x() + deltax
        y = self.winfo_y() + deltay
        self.geometry(f"+{x}+{y}")
