import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def main():
    from config import DATA_DIR
    log_path = os.path.join(DATA_DIR, "debug_log.txt")
    
    def log(msg):
        try:
            with open(log_path, "a") as f:
                f.write(f"{msg}\n")
                f.flush()
        except:
            pass

    log(f"Starting...")
    log(f"Executable: {sys.executable}")
    log(f"Frozen: {getattr(sys, 'frozen', 'Not Found')}")

    try:
        from config import DEFAULT_OUTPUT_DIR
        log(f"DEFAULT_OUTPUT_DIR is: {DEFAULT_OUTPUT_DIR}")
        
        if not os.path.exists(DEFAULT_OUTPUT_DIR):
            os.makedirs(DEFAULT_OUTPUT_DIR)
            log(f"Created output dir: {DEFAULT_OUTPUT_DIR}")
        else:
            log(f"Output dir already exists: {DEFAULT_OUTPUT_DIR}")
            
    except Exception as e:
        log(f"Error creating output dir: {e}")
        raise e

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")

    from gui.app import TutasApp
    app = TutasApp()
    app.mainloop()


if __name__ == "__main__":
    main()
