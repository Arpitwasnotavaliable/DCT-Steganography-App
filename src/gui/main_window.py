# src/gui/main_window.py

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
# No threading or queue imports for maximum stability

# Import our core logic classes
from src.core.crypto_manager import CryptoManager
from src.core.stego_core import StegoCore
from config.constants import APP_TITLE, SUPPORTED_IMAGE_EXTENSIONS

# Define the maximum size for the displayed image preview
PREVIEW_SIZE = (300, 300)

class App(ctk.CTk):
    """
    Main CustomTkinter application window.
    """
    def __init__(self):
        super().__init__()
        
        # --- 1. Setup Application Basics ---
        self.title(APP_TITLE)
        self.geometry("1000x700") 
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Configure grid layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1) 

        # --- 2. State Variables and Core Logic ---
        self.image_path = tk.StringVar(value="No image selected...")
        self.crypto_manager = CryptoManager()
        self.stego_core = StegoCore()
        self.stego_img_tk = None
        
        # --- 3. Create Widgets ---
        self._create_header_frame()
        
        main_content_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_content_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        main_content_frame.grid_columnconfigure(0, weight=1) 
        main_content_frame.grid_columnconfigure(1, weight=1) 
        
        self._create_image_display(main_content_frame) 
        self._create_input_frame(main_content_frame) 
        
        self._create_action_frame() 
        self._create_output_frame()

    def _create_header_frame(self):
        """Creates the title and image selection area."""
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header_frame.grid_columnconfigure((0, 2), weight=1)

        title_label = ctk.CTkLabel(header_frame, text=APP_TITLE, 
                                   font=ctk.CTkFont(size=24, weight="bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        btn_select_img = ctk.CTkButton(header_frame, text="📸 Select Image", 
                                       command=self._select_image_file)
        btn_select_img.grid(row=1, column=0, sticky="w", padx=(0, 10))

        self.lbl_image_path = ctk.CTkLabel(header_frame, textvariable=self.image_path, 
                                           text_color="gray")
        self.lbl_image_path.grid(row=1, column=1, sticky="ew")
        
        separator = ctk.CTkFrame(self, height=2, fg_color="gray50")
        separator.grid(row=1, column=0, padx=20, pady=5, sticky="ew")

    def _create_image_display(self, parent_frame):
        """Creates a dedicated area for displaying the image preview."""
        image_frame = ctk.CTkFrame(parent_frame)
        image_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        image_frame.grid_columnconfigure(0, weight=1)
        image_frame.grid_rowconfigure(1, weight=1) 

        preview_label = ctk.CTkLabel(image_frame, text="Image Preview", 
                                     font=ctk.CTkFont(weight="bold"))
        preview_label.grid(row=0, column=0, pady=(10, 5), sticky="n")

        self.lbl_image_preview = ctk.CTkLabel(image_frame, text="Select an image to view preview...", 
                                              width=PREVIEW_SIZE[0], height=PREVIEW_SIZE[1], 
                                              fg_color="gray20")
        self.lbl_image_preview.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")

    def _create_input_frame(self, parent_frame):
        """Creates the message and password input area."""
        input_frame = ctk.CTkFrame(parent_frame)
        input_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        input_frame.grid_columnconfigure(0, weight=1)
        
        # --- Message Input ---
        msg_label = ctk.CTkLabel(input_frame, text="Secret Message (Plaintext):", 
                                 font=ctk.CTkFont(weight="bold"))
        msg_label.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        
        self.txt_message_input = ctk.CTkTextbox(input_frame, height=100)
        self.txt_message_input.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        # --- Password Input ---
        pwd_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        pwd_frame.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
        pwd_frame.grid_columnconfigure(1, weight=1)

        pwd_label = ctk.CTkLabel(pwd_frame, text="Shared Password:", 
                                 font=ctk.CTkFont(weight="bold"))
        pwd_label.grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.entry_password = ctk.CTkEntry(pwd_frame, placeholder_text="Enter a strong shared password...", 
                                           show='*') 
        self.entry_password.grid(row=0, column=1, sticky="ew")
        
    def _create_action_frame(self):
        """Creates the HIDE/EXTRACT buttons and Progress Bar."""
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        action_frame.grid_columnconfigure((0, 1), weight=1)

        # 1. HIDE & ENCRYPT Button
        self.btn_hide = ctk.CTkButton(action_frame, text="🔐 HIDE & ENCRYPT", 
                                      command=self._hide_and_encrypt_handler, 
                                      fg_color="green", hover_color="darkgreen")
        self.btn_hide.grid(row=0, column=0, padx=(0, 10), pady=(0, 15), sticky="ew")

        # 2. EXTRACT & DECRYPT Button
        self.btn_extract = ctk.CTkButton(action_frame, text="🔓 EXTRACT & DECRYPT", 
                                        command=self._extract_and_decrypt_handler, 
                                        fg_color="darkred", hover_color="red")
        self.btn_extract.grid(row=0, column=1, padx=(10, 0), pady=(0, 15), sticky="ew")

        # Progress Bar setup
        self.progress_bar = ctk.CTkProgressBar(action_frame, mode="determinate")
        self.progress_bar.grid(row=1, column=0, columnspan=2, pady=(0, 5), sticky="ew")
        self.progress_bar.set(0)


    def _create_output_frame(self):
        """Creates the extracted message output area."""
        output_frame = ctk.CTkFrame(self)
        output_frame.grid(row=4, column=0, padx=20, pady=(5, 20), sticky="ew")
        output_frame.grid_columnconfigure(0, weight=1)

        output_label = ctk.CTkLabel(output_frame, text="Extracted Message:", 
                                    font=ctk.CTkFont(weight="bold"))
        output_label.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        # Read-only output text box
        self.txt_message_output = ctk.CTkTextbox(output_frame, height=100, state="disabled")
        self.txt_message_output.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

    # --- Helper Methods ---

    def _display_image_preview(self, filepath):
        """Loads and resizes the image for display in the preview label."""
        try:
            pil_img = Image.open(filepath).convert("RGB")
            
            ratio = min(PREVIEW_SIZE[0] / pil_img.width, PREVIEW_SIZE[1] / pil_img.height)
            new_size = (int(pil_img.width * ratio), int(pil_img.height * ratio))
            
            resized_img = pil_img.resize(new_size, Image.LANCZOS)
            
            self.stego_img_tk = ImageTk.PhotoImage(resized_img)
            
            self.lbl_image_preview.configure(image=self.stego_img_tk, text="")
            self.lbl_image_preview.image = self.stego_img_tk
            
        except Exception as e:
            self.lbl_image_preview.configure(image=None, text="Error loading image.")

    def _select_image_file(self):
        """Opens the file dialog to select a source image and displays the preview."""
        filetypes = [("Image files", f"*{ext}") for ext in SUPPORTED_IMAGE_EXTENSIONS]
        filetypes.append(("All files", "*.*"))
        
        filepath = filedialog.askopenfilename(
            title="Select Source Image",
            filetypes=filetypes
        )
        if filepath:
            self.image_path.set(filepath)
            self._display_image_preview(filepath) 

    def _update_progress(self, value):
        """Updates the progress bar visually (used for fast steps)."""
        self.progress_bar.set(value)
        self.update_idletasks() # Forces UI update

    def _set_ui_state(self, enabled: bool):
        """Enables or disables key UI components."""
        state = "normal" if enabled else "disabled"
        self.btn_hide.configure(state=state)
        self.btn_extract.configure(state=state)
        
        if not enabled:
            self.progress_bar.set(0.0)
        else:
            self.progress_bar.set(0.0)

    def _is_ready(self, action="hide") -> tuple[bool, str]:
        """Checks for common pre-action errors."""
        image_path = self.image_path.get()
        password = self.entry_password.get()

        if image_path == "No image selected..." or not os.path.exists(image_path):
            return False, "Please select a valid source image first."

        if not password:
            return False, "Please enter a shared password."
            
        if action == "hide":
            message = self.txt_message_input.get("1.0", "end-1c").strip()
            if not message:
                 return False, "Please enter a secret message to hide."

        return True, ""

    def _clear_password(self):
        """Clears the shared password entry field."""
        self.entry_password.delete(0, 'end')

    def _clear_output(self):
        """Clears the output box."""
        self.txt_message_output.configure(state="normal")
        self.txt_message_output.delete("1.0", "end")
        self.txt_message_output.configure(state="disabled")

    def _show_output(self, text: str):
        """Inserts the decrypted message into the output box."""
        self.txt_message_output.configure(state="normal")
        self.txt_message_output.delete("1.0", "end")
        self.txt_message_output.insert("1.0", text)
        self.txt_message_output.configure(state="disabled")

    # --- Core Functionality Handlers (Synchronous for Speed) ---

    def _hide_and_encrypt_handler(self):
        """
        Handles the HIDE & ENCRYPT button click.
        The UI WILL FREEZE during the process, but the operation is faster.
        """
        ready, error_msg = self._is_ready("hide")
        if not ready:
            messagebox.showerror("Input Error", error_msg)
            return

        image_path = self.image_path.get()
        password = self.entry_password.get()
        plaintext_message = self.txt_message_input.get("1.0", "end-1c").strip()
        
        self._set_ui_state(False) 

        try:
            # 1. ENCRYPT (Fast Step)
            self._update_progress(0.1) 
            full_payload = self.crypto_manager.encrypt_message(plaintext_message, password)
            self._update_progress(0.2)
            
            # 2. EMBED (SLOW STEP - UI will freeze here)
            stego_img = self.stego_core.embed_data(
                image_path, 
                full_payload, 
                progress_callback=lambda p: self.update_idletasks() 
            )
            
            self._update_progress(0.9)
            
            # 3. SAVE AS
            save_path = filedialog.asksaveasfilename(
                defaultextension=".png", 
                filetypes=[("PNG image", "*.png"), ("JPEG image", "*.jpg")],
                title="Save Stego-Image As"
            )
            
            if save_path:
                stego_img.save(save_path, format=save_path.split('.')[-1].upper())
                messagebox.showinfo("Success", f"Secret message successfully hidden and saved to:\n{save_path}\nNOTE: PNG is highly recommended.")
                
                self.txt_message_input.delete("1.0", "end")
                self._clear_output()

        except ValueError as e:
            messagebox.showerror("Embedding Error", str(e))
        except Exception as e:
            messagebox.showerror("Unexpected Error", f"An unexpected error occurred: {e}")
        finally:
            self._clear_password()
            self._set_ui_state(True) 
            self._update_progress(1.0)


    def _extract_and_decrypt_handler(self):
        """
        Handles the EXTRACT & DECRYPT button click.
        The UI WILL FREEZE during the process, but the operation is faster.
        """
        ready, error_msg = self._is_ready("extract")
        if not ready:
            messagebox.showerror("Input Error", error_msg)
            return

        image_path = self.image_path.get()
        password = self.entry_password.get()
        
        self._set_ui_state(False) 
        self._clear_output()

        try:
            # 1. EXTRACT (SLOW STEP - UI will freeze here)
            embedded_data = self.stego_core.extract_data(
                image_path, 
                progress_callback=lambda p: self.update_idletasks()
            )

            # 2. DECRYPT (Fast Step)
            self._update_progress(0.9) 
            plaintext = self.crypto_manager.decrypt_message(embedded_data, password)
            self._update_progress(1.0)

            # 3. DISPLAY
            self._show_output(plaintext)
            messagebox.showinfo("Success", "Message successfully extracted and decrypted!")

        except ValueError as e:
            messagebox.showerror("Decryption Failed", str(e))
        except Exception as e:
            messagebox.showerror("Unexpected Error", f"An unexpected error occurred: {e}")
        finally:
            self._clear_password()
            self._set_ui_state(True)