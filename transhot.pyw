import customtkinter as ctk
import keyboard
import pystray
from PIL import Image, ImageDraw
import threading
import sys
import os

# Import modules
from config import config
from core.snip import SnippingOverlayV2
from core.ocr import extract_text, extract_text_and_metrics
from core.translator import translate_text, get_supported_languages
from ui.popup import PopupResult

class TranshotV2App:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.withdraw() # Main window is hidden (Tray only)
        
        self.settings = config
        self.current_lang = self.settings.get("last_language")
        self.supported_langs = get_supported_languages()
        
        self.tray_icon = None
        self.hotkey = self.settings.get("hotkey")
        
        self.popup_window = None

        # Setup Tray
        self.setup_tray()
        
        # Setup Hotkey
        try:
            keyboard.add_hotkey(self.hotkey, self.trigger_snip)
            print(f"Hotkey '{self.hotkey}' registered.")
        except Exception as e:
            print(f"Hotkey Error: {e}")

    def setup_tray(self):
        image = self.create_tray_image(64, 64)
        menu = pystray.Menu(
            pystray.MenuItem("Snip Now", self.trigger_snip_thread),
            pystray.MenuItem("Settings", self.open_settings), # Placeholder
            pystray.MenuItem("Quit", self.quit_app)
        )
        self.tray_icon = pystray.Icon("Transhot V2", image, "Transhot V2", menu)
        
        # Run tray in separate thread
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def create_tray_image(self, width, height):
        # Generate a simple icon (Blue/White)
        image = Image.new('RGB', (width, height), "#2C3E50")
        dc = ImageDraw.Draw(image)
        dc.rectangle(
            (width // 4, height // 4, width * 3 // 4, height * 3 // 4),
            fill="#3498DB")
        return image

    def trigger_snip_thread(self, icon=None, item=None):
        self.root.after(0, self.trigger_snip)

    def trigger_snip(self):
        # Close existing popup if any
        if self.popup_window and self.popup_window.winfo_exists():
            self.popup_window.destroy()
        
        # Start Snipping overlay
        SnippingOverlayV2(self.root, self.on_capture)

    def on_capture(self, image, bbox):
        # Run processing in thread
        threading.Thread(target=self.process_capture, args=(image, bbox)).start()

    def process_capture(self, image, bbox):
        try:
            # Get text and metrics
            text, avg_line_height = extract_text_and_metrics(image)
            
            if not text:
                print("No text found.")
                return

            translated = translate_text(text, self.current_lang)
            
            # Heuristic: Match font size to source (clamped in UI)
            # If avg_line_height is 0 or crazy, the UI will clamp it.
            font_size = avg_line_height
            
            # Width: Match Snipping Box Width
            snip_width = bbox[2] - bbox[0]
            
            # Show Popup (Must be on main thread)
            self.root.after(0, lambda: self.show_popup(text, translated, bbox, snip_width, font_size))
            
        except Exception as e:
            print(f"Processing Error: {e}")

    def show_popup(self, original, translated, bbox, width, font_size):
        self.popup_window = PopupResult(
            self.root, 
            original, 
            translated, 
            bbox, 
            self.supported_langs, 
            self.current_lang,
            self.on_lang_change,
            target_width=width,
            font_size=font_size
        )

    def on_lang_change(self, choice):
        self.current_lang = choice
        self.settings.set("last_language", choice)
        # Re-translate current text? (Improvement for later)
        pass

    def open_settings(self, icon=None, item=None):
        pass

    def quit_app(self, icon=None, item=None):
        self.tray_icon.stop()
        self.root.quit()
        sys.exit()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = TranshotV2App()
    app.run()
