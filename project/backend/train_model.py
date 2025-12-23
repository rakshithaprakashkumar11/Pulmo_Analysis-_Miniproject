import os
import sys
import numpy as np
from pathlib import Path
from dotenv import load_dotenv
import json

load_dotenv()

from models.lstm_model import LSTMModel
from utils.data_loader import DataLoader
from preprocessing.image_processor import ImageProcessor


def check_and_create_demo_dataset():
    """Create a demo dataset for testing"""
    from PIL import Image

    dataset_path = Path('datasets/lung_cancer_demo')
    dataset_path.mkdir(parents=True, exist_ok=True)

    cancer_dir = dataset_path / 'cancer'
    normal_dir = dataset_path / 'normal'
    cancer_dir.mkdir(exist_ok=True)
    normal_dir.mkdir(exist_ok=True)

    if len(list(cancer_dir.glob('*.jpg'))) < 5:
        print("Creating demo dataset...")
        for i in range(20):
            cancer_img = Image.new('L', (64, 64), color=(100 + np.random.randint(0, 50)))
            normal_img = Image.new('L', (64, 64), color=(200 + np.random.randint(0, 55)))

            cancer_img.save(cancer_dir / f'cancer_{i}.jpg')
            normal_img.save(normal_dir / f'normal_{i}.jpg')

        print("Demo dataset created with 20 cancer and 20 normal images")

    return dataset_path


def main():
    print("=" * 60)
    print("LUNG CANCER DETECTION - LSTM MODEL TRAINING")
    print("=" * 60)

    # ↓↓↓ IMAGE SIZE FIXED TO 64x64 TO PREVENT OOM ↓↓↓
    IMAGE_SIZE = (64, 64)

    dataset_path = check_and_create_demo_dataset()

    print("\n1. Loading dataset...")
    data_loader = DataLoader(str(dataset_path), target_size=IMAGE_SIZE)
    train_data, val_data = data_loader.load_dataset(split_ratio=0.8)

    dataset_info = data_loader.get_dataset_info()
    print(f"Dataset loaded: {dataset_info}")

    print("\n2. Creating sequences for LSTM...")
    image_processor = ImageProcessor(target_size=IMAGE_SIZE)

    x_train_sequences = data_loader.create_sequences(train_data['images'], sequence_length=10)
    x_val_sequences = data_loader.create_sequences(val_data['images'], sequence_length=10)

    x_train = np.expand_dims(x_train_sequences, axis=-1)
    x_val = np.expand_dims(x_val_sequences, axis=-1)

    y_train = train_data['labels']
    y_val = val_data['labels']

    print(f"Training data shape: {x_train.shape}")
    print(f"Training labels shape: {y_train.shape}")
    print(f"Validation data shape: {x_val.shape}")

    print("\n3. Building LSTM model...")
    
    # ↓↓↓ FIX: Pass smaller image size to model ↓↓↓
    model = LSTMModel(sequence_length=10, image_size=IMAGE_SIZE)
    
    model.build_model(use_lightweight=True)   # <-- Updated
    model.compile_model()

    print(model.get_model_summary())

    print("\n4. Training model...")
    history = model.train(
        x_train, y_train,
        x_val, y_val,
        epochs=10,              # reduced for demo
        batch_size=4            # safe for low RAM
    )

    print("\n5. Evaluating model...")
    metrics = model.evaluate(x_val, y_val)

    print("\n" + "=" * 60)
    print("MODEL EVALUATION RESULTS")
    print("=" * 60)
    print(f"Accuracy:  {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall:    {metrics['recall']:.4f}")
    print(f"AUC:       {metrics['auc']:.4f}")
    print(f"Loss:      {metrics['loss']:.4f}")
    print("=" * 60)

    print("\n6. Saving model...")
    model_path = 'backend/models/lung_cancer_lstm_model.h5'
    model.save_model(model_path)

    metrics_path = 'backend/models/training_metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump({
            'metrics': metrics,
            'dataset_info': dataset_info,
            'architecture': 'LSTM-CNN Hybrid (Optimized)',
            'training_status': 'completed'
        }, f, indent=2)

    print("\n✓ Training complete!")
    print(f"✓ Model saved to {model_path}")
    print(f"✓ Metrics saved to {metrics_path}")


if __name__ == '__main__':
    main()
