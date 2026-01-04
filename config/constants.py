# config/constants.py

# --- Steganography Constants ---
DCT_BLOCK_SIZE = 8          # Standard JPEG block size (8x8)
QIM_DELTA = 5               # Quantization Step Size (Delta) for QIM
MIN_COEFF_INDEX = 5         # Start of middle-frequency AC coefficients (zigzag index)
MAX_COEFF_INDEX = 20        # End of middle-frequency AC coefficients (zigzag index)

# --- Security Constants ---
KEY_SIZE_BYTES = 32
SALT_SIZE_BYTES = 16
IV_SIZE_BYTES = 16
MESSAGE_LENGTH_BYTES = 4
PBKDF2_ITERATIONS = 480000

# --- File/GUI Constants ---
APP_TITLE = "Secure DCT-QIM Steganography"
SUPPORTED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png"]