import numpy as np
from PIL import Image

def compare_images(original_path: str, stego_path: str) -> dict:
    """
    Compares two images and returns quality metrics:
    - MSE (Mean Squared Error): average squared difference per pixel. Lower = more similar.
    - PSNR (Peak Signal-to-Noise Ratio, in dB): higher = more similar/invisible.
      Values above ~40 dB are considered visually indistinguishable.
    """
    img1 = np.array(Image.open(original_path).convert('RGB'), dtype=np.float64)
    img2 = np.array(Image.open(stego_path).convert('RGB'), dtype=np.float64)

    if img1.shape != img2.shape:
        raise ValueError("Images must be the same size to compare.")

    mse = np.mean((img1 - img2) ** 2)

    if mse == 0:
        psnr = float('inf')
    else:
        max_pixel = 255.0
        psnr = 20 * np.log10(max_pixel / np.sqrt(mse))

    return {"mse": round(mse, 6), "psnr": round(psnr, 2)}