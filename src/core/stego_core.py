# src/core/stego_core.py - Stable, Non-JIT Version

import numpy as np
from scipy.fftpack import dct, idct
from PIL import Image
from config.constants import DCT_BLOCK_SIZE, QIM_DELTA, MIN_COEFF_INDEX, MAX_COEFF_INDEX

# The standard 8x8 zigzag scan order for coefficient selection
ZIGZAG_INDICES = [
    0, 1, 8, 16, 9, 2, 3, 10,
    17, 24, 32, 25, 18, 11, 4, 5,
    12, 19, 26, 33, 40, 48, 41, 34,
    27, 20, 13, 6, 7, 14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36,
    29, 22, 15, 23, 30, 37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46,
    53, 60, 61, 54, 47, 55, 62, 63
]

# Create a map of the zigzag index to the (row, col) position in the 8x8 block
ZIGZAG_TO_RC = {index: (row, col) 
    for index, (row, col) in enumerate(
        (r, c) for r in range(DCT_BLOCK_SIZE) for c in range(DCT_BLOCK_SIZE)
    )
}

# Pre-calculate the (row, col) pairs for the middle-frequency AC coefficients we will use
EMBED_COEFFS = []
for i in range(MIN_COEFF_INDEX, MAX_COEFF_INDEX + 1): 
    if i < len(ZIGZAG_INDICES):
        rc_index = ZIGZAG_INDICES[i]
        EMBED_COEFFS.append(ZIGZAG_TO_RC[rc_index])

# CRITICAL: Define a fixed, known termination sequence
TERMINATION_SEQUENCE = b'\xAA\xAA\xAA\xAA' 
TERMINATION_BITS = []
for byte in TERMINATION_SEQUENCE:
    TERMINATION_BITS.extend([(byte >> i) & 1 for i in range(7, -1, -1)])
TERMINATION_BITS_COUNT = len(TERMINATION_BITS)


class StegoCore:
    """
    Handles the DCT-QIM embedding and extraction of a data payload.
    """
    
    def __init__(self):
        self.bits_per_block = len(EMBED_COEFFS)
        if self.bits_per_block == 0:
            raise ValueError("No embeddable coefficients configured.")
            
    def _apply_dct(self, block: np.ndarray) -> np.ndarray:
        """Apply 2D DCT."""
        return dct(dct(block - 128, axis=0, norm='ortho'), axis=1, norm='ortho')

    def _apply_idct(self, dct_block: np.ndarray) -> np.ndarray:
        """Apply 2D Inverse DCT."""
        return idct(idct(dct_block, axis=1, norm='ortho'), axis=0, norm='ortho') + 128
        
    def _qim_embed(self, coefficient: float, bit: int) -> float:
        """
        Quantization Index Modulation (QIM) embedding.
        """
        delta = QIM_DELTA 
        
        if bit == 0:
            q1 = np.floor((coefficient + delta) / (2 * delta)) * 2 * delta
            q2 = q1 - 2 * delta
            
            if np.abs(coefficient - q1) < np.abs(coefficient - q2):
                 return q1
            else:
                 return q2
        else: # bit == 1
            q1 = np.floor(coefficient / (2 * delta)) * 2 * delta + delta
            q2 = q1 + 2 * delta
            
            if np.abs(coefficient - q1) < np.abs(coefficient - q2):
                return q1
            else:
                return q2

    def _qim_extract(self, coefficient: float) -> int:
        """
        QIM extraction. Bit determined by the parity of the quantization index.
        """
        k_delta = np.round(coefficient / QIM_DELTA)
        
        return int(k_delta) % 2
        
    def embed_data(self, image_path: str, data: bytes, progress_callback=None) -> Image.Image:
        """
        Hides the data into the image using DCT-QIM.
        """
        data_bits = []
        for byte in data:
            data_bits.extend([(byte >> i) & 1 for i in range(7, -1, -1)])
            
        data_bits.extend(TERMINATION_BITS) 
        
        required_bits = len(data_bits)

        try:
            img = Image.open(image_path).convert("RGB")
        except FileNotFoundError:
            raise FileNotFoundError(f"Image not found at path: {image_path}")
            
        width, height = img.size
        
        num_blocks_w = width // DCT_BLOCK_SIZE
        num_blocks_h = height // DCT_BLOCK_SIZE
        total_blocks = num_blocks_w * num_blocks_h
        total_capacity_bits = total_blocks * self.bits_per_block
        
        if required_bits > total_capacity_bits:
            raise ValueError(f"Message is too large ({required_bits} bits required) for the image capacity ({total_capacity_bits} bits available).")

        img_array = np.array(img, dtype=np.float32)
        channel_array = img_array[:, :, 0].copy()
        
        bit_index = 0
        
        for r_block in range(num_blocks_h):
            r_start = r_block * DCT_BLOCK_SIZE
            r_end = r_start + DCT_BLOCK_SIZE
            
            for c_block in range(num_blocks_w):
                if bit_index >= required_bits:
                    break 

                c_start = c_block * DCT_BLOCK_SIZE
                c_end = c_start + DCT_BLOCK_SIZE

                block = channel_array[r_start:r_end, c_start:c_end]

                # 1. Apply DCT
                dct_block = self._apply_dct(block)
                
                # 2. Embed bit(s) into selected coefficients
                for r, c in EMBED_COEFFS:
                    if bit_index < required_bits:
                        current_bit = data_bits[bit_index]
                        
                        dct_block[r, c] = self._qim_embed(dct_block[r, c], current_bit)
                        
                        bit_index += 1
                    else:
                        break 
                
                # 3. Apply Inverse DCT (IDCT)
                modified_block = self._apply_idct(dct_block)
                
                # 4. Update the channel array
                channel_array[r_start:r_end, c_start:c_end] = np.clip(modified_block, 0, 255)
            
            if bit_index >= required_bits:
                break
                
            # Report progress
            if progress_callback:
                progress_callback( bit_index / required_bits )
        
        if bit_index < required_bits:
            raise ValueError("Internal Error: Ran out of space or logic failed before embedding all data.")
            
        img_array[:, :, 0] = channel_array
        
        stego_img = Image.fromarray(img_array.astype(np.uint8), 'RGB')
        
        return stego_img


    def extract_data(self, image_path: str, progress_callback=None) -> bytes:
        """
        Extracts the data payload from the image.
        """
        try:
            img = Image.open(image_path).convert("RGB")
        except FileNotFoundError:
            raise FileNotFoundError(f"Image not found at path: {image_path}")
            
        width, height = img.size
        img_array = np.array(img, dtype=np.float32)
        
        channel_array = img_array[:, :, 0].copy()
        
        num_blocks_w = width // DCT_BLOCK_SIZE
        num_blocks_h = height // DCT_BLOCK_SIZE
        total_blocks = num_blocks_w * num_blocks_h
        
        extracted_bits = []
        is_finished = False

        for r_block in range(num_blocks_h):
            r_start = r_block * DCT_BLOCK_SIZE
            r_end = r_start + DCT_BLOCK_SIZE
            
            for c_block in range(num_blocks_w):
                c_start = c_block * DCT_BLOCK_SIZE
                c_end = c_start + DCT_BLOCK_SIZE
                
                block = channel_array[r_start:r_end, c_start:c_end]

                # 1. Apply DCT
                dct_block = self._apply_dct(block)
                
                # 2. Extract bit(s) from selected coefficients
                for r, c in EMBED_COEFFS:
                    extracted_bit = self._qim_extract(dct_block[r, c])
                    extracted_bits.append(extracted_bit)
                    
                    # Check for the fixed termination sequence
                    if len(extracted_bits) >= TERMINATION_BITS_COUNT:
                        last_bits = extracted_bits[-TERMINATION_BITS_COUNT:]
                        if last_bits == TERMINATION_BITS:
                            is_finished = True
                            break 
                
                if is_finished:
                    break 

                # Report progress
                if progress_callback:
                    progress_callback( (r_block * num_blocks_w + c_block) / total_blocks )

            if is_finished:
                break 

        if not is_finished:
            raise ValueError("No complete message found in the image. Data may be corrupted or not present.")

        final_bits = extracted_bits[:-TERMINATION_BITS_COUNT] 
        
        byte_data = bytearray()
        for i in range(0, len(final_bits) - (len(final_bits) % 8), 8):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | final_bits[i + j]
            byte_data.append(byte)
            
        return bytes(byte_data)