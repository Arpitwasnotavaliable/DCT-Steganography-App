# src/main.py

# This is the main entry point for the application.
# It handles the initial setup and starts the GUI loop.

# We need to make sure the CustomTkinter module is installed
# and then call the class that sets up the main window.

if __name__ == "__main__":
    try:
        from src.gui.main_window import App
        
        # Create and run the application instance
        app = App()
        app.mainloop()

    except ImportError:
        # This will catch if the user hasn't installed the required libraries
        import tkinter as tk
        from tkinter import messagebox
        
        # Simple error box, since CTk might not be available
        root = tk.Tk()
        root.withdraw() # Hide the main window
        messagebox.showerror(
            "Library Error", 
            "The application could not start because a required Python library (e.g., CustomTkinter, cryptography, numpy, scipy, or pillow) is missing.\n\nPlease follow the setup instructions in README.md to install all dependencies."
        )
        root.destroy()
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Runtime Error",
            f"An unexpected error occurred during application startup: {e}"
        )
        root.destroy()