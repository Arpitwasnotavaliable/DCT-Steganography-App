# Secure DCT-QIM Steganography Application

This application allows you to securely hide an encrypted plaintext message inside a standard image file (like a PNG or JPEG). It uses a technique called **Discrete Cosine Transform (DCT) with Quantization Index Modulation (QIM)** for hiding, and **AES-256 with PBKDF2** for encryption.

---

## 🚀 Setup Guide for Absolute Beginners

You must follow these steps in order to run the application on your computer.

### Step 1: Install Python

Python is the core language the application is written in.

1.  **Download:** Go to the official Python website: `https://www.python.org/downloads/`.
2.  **Installer:** Download the latest stable version (e.g., Python 3.11 or newer) for your operating system (Windows or macOS).
3.  **Installation (CRITICAL STEP):**
    * **Windows:** When the installer starts, **MAKE SURE** to check the box that says: **"Add python.exe to PATH"**. This is essential.
    * **macOS:** The installer usually handles the PATH automatically.
    * Click "Install Now" and follow the prompts.
4.  **Verify:** Open your computer's **Command Prompt** (Windows) or **Terminal** (macOS/Linux) and type the following command. You should see a version number (e.g., `Python 3.11.5`):
    ```bash
    python --version
    ```

### Step 2: Install Required Libraries

Our application uses five external libraries. We will use the `pip` tool (which came with Python) to install them.

1.  **Navigate:** Open your **Command Prompt/Terminal** and use the `cd` command to navigate to the main directory of this project (`/Secure_Steganography_App/`).
2.  **Install:** Run this single command to install all required libraries from the `requirements.txt` file:
    ```bash
    pip install -r requirements.txt
    ```
    This may take a moment. Wait until it finishes completely.

### Step 3: Run the Application

Once the libraries are installed, you can start the program.

1.  **Run:** From the same project directory in your **Command Prompt/Terminal**, execute the main script:
    ```bash
    python src/main.py
    ```
2.  The professional, dark-themed application window should appear!

---

## 📝 How to Use the Application

### A. Hiding a Message (Encryption & Embedding)

1.  **Select Image:** Click the **"📸 Select Image"** button and choose a high-quality image (PNG or JPEG) to hide your message within.
2.  **Type Message:** In the **"Secret Message (Plaintext)"** box, type the message you wish to hide.
3.  **Set Password:** In the **"Shared Password"** field, enter a strong password. **You MUST share this exact password** with the recipient to allow them to extract the message later. The password is hidden with asterisks (\*).
4.  **Hide:** Click the **"🔐 HIDE & ENCRYPT"** button.
    * The application will encrypt your message and embed it using the DCT-QIM method.
    * A **Save File Dialog** will appear. Choose a location and a name for your **new image file**.
    * **IMPORTANT:** It is highly recommended to save the output as a **PNG** file to prevent JPEG compression from destroying the hidden data.
5.  **Success:** A confirmation box will appear when the process is complete. You can now send the new image file to your intended recipient.

### B. Extracting a Message (Extraction & Decryption)

1.  **Select Image:** Click the **"📸 Select Image"** button and choose the **stego-image** (the image containing the hidden message).
2.  **Enter Password:** In the **"Shared Password"** field, enter the **EXACT SAME PASSWORD** that was used to hide the message.
3.  **Extract:** Click the **"🔓 EXTRACT & DECRYPT"** button.
4.  **View Output:**
    * If the process is successful, the hidden message will appear in the **"Extracted Message"** box.
    * If you enter the wrong password, you will receive an error because the application cannot correctly decrypt the data.