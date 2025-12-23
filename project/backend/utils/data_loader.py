import os
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image
import random

class DataLoader:
    def __init__(self, dataset_path: str, target_size: Tuple[int, int] = (224, 224)):
        self.dataset_path = Path(dataset_path)
        self.target_size = target_size
        self.images = []
        self.labels = []

    def load_dataset(self, split_ratio: float = 0.8) -> Tuple[dict, dict]:
        """
        Load dataset from directory structure
        Expected structure:
        dataset/
            cancer/
                image1.jpg
                image2.jpg
            normal/
                image3.jpg
        """
        self._collect_images()

        if len(self.images) == 0:
            raise ValueError(f"No images found in {self.dataset_path}")

        combined = list(zip(self.images, self.labels))
        random.shuffle(combined)
        self.images, self.labels = zip(*combined)

        split_idx = int(len(self.images) * split_ratio)

        train_images = self.images[:split_idx]
        train_labels = self.labels[:split_idx]

        val_images = self.images[split_idx:]
        val_labels = self.labels[split_idx:]

        train_data = {
            'images': np.array(train_images),
            'labels': np.array(train_labels)
        }

        val_data = {
            'images': np.array(val_images),
            'labels': np.array(val_labels)
        }

        return train_data, val_data

    def _collect_images(self):
        """Collect all images from dataset directory"""
        class_labels = {'cancer': 1, 'normal': 0}

        for class_name, label in class_labels.items():
            class_dir = self.dataset_path / class_name
            if not class_dir.exists():
                continue

            for img_file in class_dir.glob('*'):
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.dcm']:
                    try:
                        if img_file.suffix.lower() == '.dcm':
                            img_array = self._load_dicom(str(img_file))
                        else:
                            img_array = self._load_image(str(img_file))

                        self.images.append(img_array)
                        self.labels.append(label)
                    except Exception as e:
                        print(f"Error loading {img_file}: {str(e)}")

    def _load_image(self, image_path: str) -> np.ndarray:
        """Load standard image formats"""
        img = Image.open(image_path).convert('L')
        img_resized = img.resize(self.target_size, Image.Resampling.LANCZOS)
        img_array = np.array(img_resized, dtype=np.float32) / 255.0
        return img_array

    def _load_dicom(self, dicom_path: str) -> np.ndarray:
        """Load DICOM medical image files"""
        try:
            import pydicom
            ds = pydicom.dcmread(dicom_path)
            pixel_array = ds.pixel_array
            pixel_array = np.clip(pixel_array, 0, 255)
            img = Image.fromarray(pixel_array.astype(np.uint8))
            img = img.convert('L')
            img_resized = img.resize(self.target_size, Image.Resampling.LANCZOS)
            img_array = np.array(img_resized, dtype=np.float32) / 255.0
            return img_array
        except ImportError:
            print("pydicom not installed. Skipping DICOM file.")
            return None

    def create_sequences(self, images: np.ndarray, sequence_length: int = 10) -> np.ndarray:
        """Create sequences from images for LSTM"""
        sequences = []
        for img in images:
            seq = self._augment_to_sequence(img, sequence_length)
            sequences.append(seq)
        return np.array(sequences, dtype=np.float32)

    def _augment_to_sequence(self, image: np.ndarray, length: int) -> np.ndarray:
        """Create sequence with temporal augmentation"""
        sequence = []
        base_image = image.copy()

        for i in range(length):
            noise_level = (i / length) * 0.05
            noise = np.random.normal(0, noise_level, base_image.shape)
            augmented = np.clip(base_image + noise, 0, 1)
            sequence.append(augmented)

        return np.array(sequence, dtype=np.float32)

    def get_dataset_info(self) -> dict:
        """Get information about loaded dataset"""
        return {
            'total_images': len(self.images),
            'cancer_images': sum(1 for label in self.labels if label == 1),
            'normal_images': sum(1 for label in self.labels if label == 0),
            'image_size': self.target_size,
            'class_distribution': {
                'cancer': sum(1 for label in self.labels if label == 1),
                'normal': sum(1 for label in self.labels if label == 0)
            }
        }
