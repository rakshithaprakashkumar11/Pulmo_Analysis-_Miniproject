import cv2
import numpy as np
from PIL import Image
import io
from typing import Tuple

class ImageProcessor:
    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        self.target_size = target_size

    def preprocess_image(self, image_data, image_type: str = 'xray') -> np.ndarray:
        """
        Preprocess medical image for LSTM model input
        Supports both X-ray and CT scan images
        """
        if isinstance(image_data, bytes):
            image = Image.open(io.BytesIO(image_data)).convert('L')
        else:
            image = image_data

        image_array = np.array(image, dtype=np.float32)

        image_resized = cv2.resize(image_array, self.target_size, interpolation=cv2.INTER_LINEAR)

        image_normalized = image_resized / 255.0

        if image_type.lower() == 'ct':
            image_normalized = self._apply_ct_specific_preprocessing(image_normalized)
        else:
            image_normalized = self._apply_xray_specific_preprocessing(image_normalized)

        image_normalized = np.clip(image_normalized, 0, 1)

        return image_normalized

    def _apply_xray_specific_preprocessing(self, image: np.ndarray) -> np.ndarray:
        """Apply X-ray specific preprocessing"""
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        image_enhanced = clahe.apply((image * 255).astype(np.uint8))
        image_normalized = image_enhanced / 255.0

        return image_normalized

    def _apply_ct_specific_preprocessing(self, image: np.ndarray) -> np.ndarray:
        """Apply CT scan specific preprocessing"""
        mean = np.mean(image)
        std = np.std(image)
        if std > 0:
            image_normalized = (image - mean) / std
            image_normalized = np.clip(image_normalized, -3, 3)
            image_normalized = (image_normalized + 3) / 6

        return image_normalized

    def create_sequence(self, image: np.ndarray, sequence_length: int = 10) -> np.ndarray:
        """
        Create a sequence from a single image for LSTM processing
        Applies temporal augmentation to simulate sequence
        """
        sequence = []
        base_image = image.copy()

        for i in range(sequence_length):
            noise_level = (i / sequence_length) * 0.1
            noise = np.random.normal(0, noise_level, base_image.shape)
            augmented = np.clip(base_image + noise, 0, 1)

            sequence.append(augmented)

        return np.array(sequence, dtype=np.float32)

    def batch_preprocess(self, images_list, image_type: str = 'xray') -> np.ndarray:
        """Preprocess a batch of images"""
        processed_images = []

        for img in images_list:
            processed = self.preprocess_image(img, image_type)
            processed_images.append(processed)

        return np.array(processed_images, dtype=np.float32)
