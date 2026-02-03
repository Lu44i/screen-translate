import tkinter as tk
from PIL import ImageGrab
import ctypes

class SnippingOverlayV2(tk.Toplevel):
    def __init__(self, master, on_capture):
        super().__init__(master)
        self.on_capture = on_capture
        
        # Windows-specific: Get Virtual Screen Metrics (All Monitors)
        user32 = ctypes.windll.user32
        # SM_XVIRTUALSCREEN = 76, SM_YVIRTUALSCREEN = 77
        # SM_CXVIRTUALSCREEN = 78, SM_CYVIRTUALSCREEN = 79
        self.offset_x = user32.GetSystemMetrics(76)
        self.offset_y = user32.GetSystemMetrics(77)
        width = user32.GetSystemMetrics(78)
        height = user32.GetSystemMetrics(79)

        self.geometry(f"{width}x{height}+{self.offset_x}+{self.offset_y}")
        self.overrideredirect(True) # Frameless
        self.attributes("-alpha", 0.3)
        self.attributes("-topmost", True)
        self.configure(bg='black')
        self.configure(cursor="cross")
        
        # CRITICAL: Force focus and grab all events so keys (Escape) work
        self.after(100, self.focus_force)
        self.after(100, self.grab_set)

        self.canvas = tk.Canvas(self, cursor="cross", bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.start_x = None
        self.start_y = None
        self.current_x = None
        self.current_y = None
        self.rect_id = None

        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<Escape>", self.close)

    def on_press(self, event):
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y, 
            outline='white', width=2
        )

    def on_drag(self, event):
        self.current_x = self.canvas.canvasx(event.x)
        self.current_y = self.canvas.canvasy(event.y)
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, self.current_x, self.current_y)

    def on_release(self, event):
        if self.start_x and self.current_x:
            # Calculate coordinates (Relative to Window)
            rel_x1 = min(self.start_x, self.current_x)
            rel_y1 = min(self.start_y, self.current_y)
            rel_x2 = max(self.start_x, self.current_x)
            rel_y2 = max(self.start_y, self.current_y)

            self.close()

            if (rel_x2 - rel_x1) > 10 and (rel_y2 - rel_y1) > 10:
                try:
                    # Convert to Absolute Screen Coordinates
                    abs_x1 = int(rel_x1 + self.offset_x)
                    abs_y1 = int(rel_y1 + self.offset_y)
                    abs_x2 = int(rel_x2 + self.offset_x)
                    abs_y2 = int(rel_y2 + self.offset_y)
                    
                    bbox = (abs_x1, abs_y1, abs_x2, abs_y2)
                    
                    # Grab using absolute coordinates (all=True indicates checks all screens)
                    image = ImageGrab.grab(bbox=bbox, all_screens=True)
                    
                    # Capture finished, return image AND coordinates
                    self.on_capture(image, bbox)
                except Exception as e:
                    print(f"Capture error: {e}")

    def close(self, event=None):
        self.destroy()

