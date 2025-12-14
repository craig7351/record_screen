import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
import numpy as np
import mss
import threading
import time
import os
import shutil
import ctypes

# Set DPI Awareness to handle 4K monitors correctly
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

class ScreenRecorder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Recorder Controller")
        self.root.geometry("500x350")
        self.root.attributes('-topmost', True) # Keep controller on top

        self.is_recording = False
        self.output_filename = "temp_recording.mp4"
        self.recording_thread = None

        self.fullscreen_mode = False # Flag for true full screen

        # --- UI Elements ---
        tk.Label(self.root, text="Step 1: Adjust Window OR Click Full Screen\nStep 2: Press Start").pack(pady=5)
        
        # Dynamic Coords Label
        self.coord_label = tk.Label(self.root, text="Area: N/A", fg="blue")
        self.coord_label.pack()

        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(pady=5)

        # Row 1 Buttons
        self.frame_mode = tk.Frame(self.btn_frame)
        self.frame_mode.pack(pady=2)
        
        self.btn_region = tk.Button(self.frame_mode, text="Region Mode", command=self.set_region_mode, bg="#eeeeee")
        self.btn_region.pack(side=tk.LEFT, padx=5)

        self.btn_fullscreen = tk.Button(self.frame_mode, text="Full Screen", command=self.set_fullscreen, bg="#eebb99")
        self.btn_fullscreen.pack(side=tk.LEFT, padx=5)

        # Row 2 Buttons
        self.frame_action = tk.Frame(self.btn_frame)
        self.frame_action.pack(pady=2)

        self.btn_start = tk.Button(self.frame_action, text="Start Recording", command=self.start_recording, bg="#ddffdd")
        self.btn_start.pack(side=tk.LEFT, padx=5)

        self.btn_stop = tk.Button(self.frame_action, text="Stop", command=self.stop_recording, state=tk.DISABLED, bg="#ffdddd")
        self.btn_stop.pack(side=tk.LEFT, padx=5)

        # --- Sub-window for selection ---
        self.area_window = tk.Toplevel(self.root)
        self.area_window.title("Recording Area (Resize Me)")
        self.area_window.geometry("800x600")
        self.area_window.attributes('-alpha', 0.5) # Semi-transparent
        self.area_window.configure(bg='green')
        # Remove standard window decorations if desired, but user wants "simple", standard window is easiest to resize
        
        # Bind move/resize event
        self.area_window.bind('<Configure>', self.update_coords_display)

        # Bring area window to front initially
        self.area_window.lift()

    def set_fullscreen(self):
        self.fullscreen_mode = True
        w = self.root.winfo_screenwidth()
        h = self.root.winfo_screenheight()
        
        # Hide green window, we are recording EVERYTHING
        self.area_window.withdraw()
        
        self.coord_label.config(text=f"MODE: Full Screen ({w}x{h})\nTaskbar included")

    def set_region_mode(self):
        self.fullscreen_mode = False
        self.area_window.deiconify()
        self.area_window.lift()
        self.update_coords_display()

    def start_recording(self):
        if self.fullscreen_mode:
            # Full Screen logic: 0,0 to screen w/h
            w = self.root.winfo_screenwidth()
            h = self.root.winfo_screenheight()
            self.rect = {
                'top': 0, 
                'left': 0, 
                'width': w, 
                'height': h
            }
        else:
            # Window Mode logic
            x = self.area_window.winfo_x()
            y = self.area_window.winfo_y()
            w = self.area_window.winfo_width()
            h = self.area_window.winfo_height()

            # Debug Info: Before Hide
            print(f"\n[DEBUG] Start Recording - Window Geometry: x={x}, y={y}, w={w}, h={h}")
            tl_x, tl_y = self.area_window.winfo_rootx(), self.area_window.winfo_rooty()
            br_x, br_y = tl_x + w, tl_y + h
            print(f"[DEBUG] Selection Area: Top-Left=({tl_x}, {tl_y}), Bottom-Right=({br_x}, {br_y})")

            self.rect = {
                'top': tl_y, 
                'left': tl_x, 
                'width': w, 
                'height': h
            }
            
            # Hide window only in region mode (it's already hidden in fullscreen)
            self.area_window.withdraw()
        
        # Ensure dimensions are even for video encoding (some codecs require it)
        if self.rect['width'] % 2 != 0: self.rect['width'] -= 1
        if self.rect['height'] % 2 != 0: self.rect['height'] -= 1

        # Debug Final Rect
        print(f"[DEBUG] Recording Rect: {self.rect}")

        # 3. Update buttons
        self.is_recording = True
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.btn_fullscreen.config(state=tk.DISABLED)
        self.btn_region.config(state=tk.DISABLED)

        # 4. Start Thread
        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.start()

    def record_screen(self):
        # Setup codec
        fourcc = cv2.VideoWriter_fourcc(*'mp4v') # or 'H264' if available, 'mp4v' is safer
        out = cv2.VideoWriter(self.output_filename, fourcc, 20.0, (self.rect['width'], self.rect['height']))

        sct = mss.mss()

        while self.is_recording:
            # Capture screen
            img = sct.grab(self.rect)
            frame = np.array(img)
            
            # Convert BGRA to BGR
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            
            out.write(frame)
            
            # Limit framerate slightly? 20fps is target.
            # mss is fast, but let's just write as fast as we can catch up loop or add tiny sleep if needed. 
            # Simple loop usually results in variable fps close to max IO. video writer assumes constant 20.
            # Ideally we sync time, but for "simplest" solution, simple loop is fine.

        out.release()
        
    def stop_recording(self):
        self.is_recording = False
        if self.recording_thread:
            self.recording_thread.join()

        # Restore buttons
        self.btn_start.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        self.btn_fullscreen.config(state=tk.NORMAL)
        self.btn_region.config(state=tk.NORMAL)
        
        # Show area window again if in region mode, or specific logic?
        # Let's default to showing it again and resetting to region mode for clarity?
        # Or stay in fullscreen mode?
        # User might usually do one recording then save.
        # Let's stay in current mode.
        if not self.fullscreen_mode:
            self.area_window.deiconify()
            self.area_window.update_idletasks() # Ensure window is drawn to get accurate coords

            # Debug Info: After Restore
            x = self.area_window.winfo_x()
            y = self.area_window.winfo_y()
            w = self.area_window.winfo_width()
            h = self.area_window.winfo_height()
            print(f"\n[DEBUG] Stop Recording - Window Geometry: x={x}, y={y}, w={w}, h={h}")
            tl_x, tl_y = self.area_window.winfo_rootx(), self.area_window.winfo_rooty()
            br_x, br_y = tl_x + w, tl_y + h
            print(f"[DEBUG] Restored Area: Top-Left=({tl_x}, {tl_y}), Bottom-Right=({br_x}, {br_y})")
        else:
             self.coord_label.config(text=f"MODE: Full Screen (Ready again)")

        # Ask where to save
        self.save_file()

    def save_file(self):
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".mp4",
                filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")],
                title="Save Recording As..."
            )
            if filepath:
                if os.path.exists(self.output_filename):
                    shutil.move(self.output_filename, filepath)
                    messagebox.showinfo("Success", f"Video saved to:\n{filepath}")
                else:
                    messagebox.showerror("Error", "Temp recording file not found!")
            else:
                # User cancelled save, maybe keep temp file? Or simple delete.
                # User said "Stop -> Jump out ask where to save". If cancel, assume discard or user made mistake.
                # For safety, let's not delete it immediately if user cancelled, but for "simple" logic, maybe just leave it as temp_recording.mp4
                pass
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def update_coords_display(self, event=None):
        try:
            # We want the root coordinates (screen absolute)
            x = self.area_window.winfo_rootx()
            y = self.area_window.winfo_rooty()
            w = self.area_window.winfo_width()
            h = self.area_window.winfo_height()
            
            self.coord_label.config(text=f"X:{x} Y:{y} W:{w} H:{h}")
        except:
            pass

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ScreenRecorder()
    app.run()
