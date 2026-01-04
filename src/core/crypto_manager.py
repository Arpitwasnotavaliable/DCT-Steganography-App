# src/core/crypto_manager.py

import os
import struct
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from config.constants import SALT_SIZE_BYTES, IV_SIZE_BYTES, KEY_SIZE_BYTES, MESSAGE_LENGTH_BYTES, PBKDF2_ITERATIONS

class CryptoManager:
    """
    Handles all cryptographic operations: key derivation, encryption, and decryption.
    Uses AES-256 in CBC mode.
    """

    @staticmethod
    def _derive_key(password: str, salt: bytes) -> bytes:
        """
        Derives a strong 256-bit AES key from the password and salt using PBKDF2.
        """
        password_bytes = password.encode()

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE_BYTES,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
            backend=default_backend()
        )
        return kdf.derive(password_bytes)

    def encrypt_message(self, plaintext_message: str, password: str) -> bytes:
        """
        Encrypts the message and prepends the salt, IV, and message length.
        """
        message_bytes = plaintext_message.encode('utf-8')
        
        salt = os.urandom(SALT_SIZE_BYTES)
        iv = os.urandom(IV_SIZE_BYTES)

        key = self._derive_key(password, salt)

        # AES-256 CBC requires PKCS7 padding
        block_size = algorithms.AES.block_size // 8
        padding_len = block_size - (len(message_bytes) % block_size)
        padded_data = message_bytes + bytes([padding_len] * padding_len)
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        encrypted_length_bytes = struct.pack('<I', len(ciphertext))

        full_payload = salt + iv + encrypted_length_bytes + ciphertext
        return full_payload

    def decrypt_message(self, embedded_data: bytes, password: str) -> str:
        """
        Extracts salt, IV, and ciphertext, then decrypts the message.
        """
        if len(embedded_data) < SALT_SIZE_BYTES + IV_SIZE_BYTES + MESSAGE_LENGTH_BYTES:
            raise ValueError("Embedded data is too short or malformed.")
        
        salt = embedded_data[:SALT_SIZE_BYTES]
        iv = embedded_data[SALT_SIZE_BYTES:SALT_SIZE_BYTES + IV_SIZE_BYTES]
        
        length_start = SALT_SIZE_BYTES + IV_SIZE_BYTES
        length_end = length_start + MESSAGE_LENGTH_BYTES
        encrypted_length = struct.unpack('<I', embedded_data[length_start:length_end])[0]
        
        ciphertext = embedded_data[length_end:]
        
        if len(ciphertext) != encrypted_length:
             raise ValueError("Extracted message length mismatch.")
             
        if len(ciphertext) % (algorithms.AES.block_size // 8) != 0:
            raise ValueError("Ciphertext size is not a multiple of the AES block size. Data corruption/wrong message.")

        key = self._derive_key(password, salt)

        try:
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            
            padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        except Exception:
            # Catch decryption errors (often due to wrong key/password)
            raise ValueError("Decryption failed. Check your password or the image data.")

        # Remove PKCS7 padding
        padding_len = padded_plaintext[-1]
        if padding_len > len(padded_plaintext) or padding_len == 0:
            raise ValueError("Decryption failed. Padding is invalid. Check your password.")
            
        plaintext_bytes = padded_plaintext[:-padding_len]
        
        return plaintext_bytes.decode('utf-8')