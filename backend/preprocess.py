from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
import os


def preprocess_image(image_path, output_path):
    """
    Preprocess image for ML model:
    - Resize
    - Convert to RGB
    - Noise reduction
    - Normalize
    - Enhance contrast & brightness
    """

    # Open image
    img = Image.open(image_path)

    # Convert to RGB
    img = img.convert("RGB")

    # Resize image (CNN standard)
    img = img.resize((224, 224))

    # Noise reduction (Gaussian blur)
    img = img.filter(ImageFilter.GaussianBlur(radius=1))

    # Enhance contrast
    contrast = ImageEnhance.Contrast(img)
    img = contrast.enhance(1.2)

    # Enhance brightness
    brightness = ImageEnhance.Brightness(img)
    img = brightness.enhance(1.1)

    # Convert to NumPy array and normalize
    img_array = np.array(img) / 255.0

    # Convert back to image (for storage)
    processed_img = Image.fromarray((img_array * 255).astype("uint8"))

    # Save processed image
    processed_img.save(output_path)

    return output_path

