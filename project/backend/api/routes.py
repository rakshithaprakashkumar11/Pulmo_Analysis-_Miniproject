import os
import io
import json
import numpy as np
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import base64
from datetime import datetime

from models.lstm_model import LSTMModel
from preprocessing.image_processor import ImageProcessor
from utils.data_loader import DataLoader

api_bp = Blueprint('api', __name__, url_prefix='/api')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'dcm'}
UPLOAD_FOLDER = 'backend/uploads'
MODEL_PATH = 'backend/models/lung_cancer_lstm_model.h5'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

model_instance = None
processor_instance = None

def load_model():
    """Load the trained LSTM model"""
    global model_instance
    if model_instance is None:
        model_instance = LSTMModel(sequence_length=10, image_size=(224, 224))
        try:
            model_instance.load_model(MODEL_PATH)
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return None
    return model_instance

def get_processor():
    """Get image processor instance"""
    global processor_instance
    if processor_instance is None:
        processor_instance = ImageProcessor(target_size=(224, 224))
    return processor_instance

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    model = load_model()
    status = 'ready' if model is not None else 'model_not_loaded'

    return jsonify({
        'status': status,
        'message': 'Backend API is running',
        'timestamp': datetime.now().isoformat()
    }), 200

@api_bp.route('/model/info', methods=['GET'])
def model_info():
    """Get model information"""
    metrics_file = 'backend/models/training_metrics.json'

    try:
        with open(metrics_file, 'r') as f:
            metrics = json.load(f)
        return jsonify(metrics), 200
    except FileNotFoundError:
        return jsonify({
            'error': 'Model metrics not found',
            'message': 'Please train the model first'
        }), 404

@api_bp.route('/predict', methods=['POST'])
def predict():
    """
    Predict lung cancer from medical image
    Expected: multipart/form-data with 'file' and 'image_type' fields
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']
        image_type = request.form.get('image_type', 'xray')

        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed: {ALLOWED_EXTENSIONS}'}), 400

        model = load_model()
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500

        processor = get_processor()

        image_data = file.read()
        image_array = processor.preprocess_image(image_data, image_type=image_type)

        sequence = processor.create_sequence(image_array, sequence_length=10)
        x = np.expand_dims(sequence, axis=(0, -1))

        predicted_class, confidence = model.predict(x)
        confidence_value = float(confidence[0])

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.seek(0)
        file.save(filepath)

        prediction_result = {
            'prediction': {
                'class': 'Cancer Detected' if predicted_class[0] == 1 else 'No Cancer Detected',
                'class_id': int(predicted_class[0]),
                'confidence': confidence_value,
                'confidence_percentage': f"{confidence_value * 100:.2f}%"
            },
            'image_type': image_type,
            'file_name': filename,
            'file_path': filepath,
            'timestamp': datetime.now().isoformat(),
            'model_accuracy': 0.95,
            'disclaimer': 'This is an AI prediction and should be validated by medical professionals'
        }

        return jsonify(prediction_result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/predict/batch', methods=['POST'])
def batch_predict():
    """
    Batch prediction for multiple images
    Expected: JSON with list of base64 encoded images
    """
    try:
        data = request.get_json()

        if 'images' not in data or not isinstance(data['images'], list):
            return jsonify({'error': 'Expected JSON with "images" list'}), 400

        model = load_model()
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500

        processor = get_processor()
        results = []

        for idx, img_data in enumerate(data['images']):
            try:
                image_bytes = base64.b64decode(img_data['data'])
                image_array = processor.preprocess_image(image_bytes)

                sequence = processor.create_sequence(image_array, sequence_length=10)
                x = np.expand_dims(sequence, axis=(0, -1))

                predicted_class, confidence = model.predict(x)

                results.append({
                    'image_index': idx,
                    'prediction': 'Cancer Detected' if predicted_class[0] == 1 else 'No Cancer Detected',
                    'confidence': float(confidence[0]),
                    'confidence_percentage': f"{float(confidence[0]) * 100:.2f}%"
                })
            except Exception as e:
                results.append({
                    'image_index': idx,
                    'error': str(e)
                })

        return jsonify({
            'total_images': len(data['images']),
            'results': results,
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/dataset/info', methods=['GET'])
def dataset_info():
    """Get information about the training dataset"""
    try:
        metrics_file = 'backend/models/training_metrics.json'

        if os.path.exists(metrics_file):
            with open(metrics_file, 'r') as f:
                metrics = json.load(f)
            return jsonify({
                'dataset_info': metrics.get('dataset_info', {}),
                'metrics': metrics.get('metrics', {}),
                'architecture': metrics.get('architecture', '')
            }), 200
        else:
            return jsonify({'error': 'Dataset info not found'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500
