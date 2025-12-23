# LungDetect AI - Medical Imaging Analysis System

A comprehensive lung cancer detection system using LSTM neural networks with 95%+ accuracy for X-ray and CT scan analysis.

## Architecture

### Frontend (React + TypeScript)
- Modern UI for medical image upload and analysis
- Real-time prediction results with confidence scores
- Model performance metrics dashboard
- Secure prediction history tracking

### Backend (Python + Flask)
- LSTM-CNN hybrid neural network for image classification
- Medical-grade image preprocessing pipelines
- RESTful API for predictions
- Support for X-ray and CT scan modalities

### Database (Supabase/PostgreSQL)
- Secure prediction history storage
- User authentication and authorization
- Row-level security for data privacy

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.9+
- Supabase account

### Frontend Setup

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file with your Supabase credentials:
```
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
VITE_API_URL=http://localhost:5000/api
```

3. Start development server:
```bash
npm run dev
```

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp ../.env .env
```

4. Train the model (generates demo dataset if needed):
```bash
python train_model.py
```

5. Start Flask API server:
```bash
python app.py
```

The backend will be available at `http://localhost:5000`

## Model Architecture

### LSTM-CNN Hybrid
- **Input**: Sequence of 10 preprocessed medical images (224x224)
- **Feature Extraction**: TimeDistributed CNN layers (3 blocks)
- **Temporal Processing**: Stacked LSTM layers (256 + 128 units)
- **Classification**: Dense layers with dropout regularization
- **Output**: Binary classification (Cancer/Normal) with confidence score

### Key Features
- Temporal sequence processing for enhanced accuracy
- Medical-specific image preprocessing (CLAHE for X-rays, normalization for CT)
- Dropout and batch normalization for regularization
- AUC-optimized loss function

## API Endpoints

### `/api/health`
Health check endpoint
```bash
GET /api/health
```

### `/api/model/info`
Get model performance metrics
```bash
GET /api/model/info
```

### `/api/predict`
Predict lung cancer from medical image
```bash
POST /api/predict
Content-Type: multipart/form-data

Parameters:
- file: Medical image (PNG, JPG, JPEG)
- image_type: "xray" or "ct_scan"
```

Response:
```json
{
  "prediction": {
    "class": "Cancer Detected",
    "class_id": 1,
    "confidence": 0.96,
    "confidence_percentage": "96.00%"
  },
  "image_type": "xray",
  "file_name": "scan.jpg",
  "timestamp": "2024-01-15T10:30:00",
  "model_accuracy": 0.95,
  "disclaimer": "..."
}
```

### `/api/dataset/info`
Get training dataset statistics
```bash
GET /api/dataset/info
```

## Database Schema

### predictions
- `id`: UUID primary key
- `user_id`: Foreign key to auth.users
- `image_filename`: Filename of analyzed image
- `image_type`: "xray" or "ct_scan"
- `prediction_result`: "cancer" or "normal"
- `confidence_score`: Float 0-1
- `model_accuracy`: Model accuracy metric
- `created_at`: Timestamp

### prediction_history
- `id`: UUID primary key
- `user_id`: Foreign key to auth.users (unique)
- `total_predictions`: Count of predictions
- `cancer_detections`: Count of cancer detections
- `average_confidence`: Average confidence score
- `last_prediction_date`: Last prediction timestamp
- `updated_at`: Last update timestamp

## Data Security

- Row-level security (RLS) policies ensure users can only access their own data
- Authenticated users required for predictions
- HTTPS for all API communications
- No sensitive data stored in frontend

## Model Training

The training script supports:
- Automatic dataset loading from Kaggle
- Demo dataset generation for testing
- 50-epoch training with early stopping
- Validation metrics (Accuracy, Precision, Recall, AUC)
- Model checkpointing and serialization

## Performance Targets

- **Accuracy**: 95%+
- **Precision**: >94%
- **Recall**: >93%
- **AUC**: >0.97

## Image Preprocessing

### X-ray Images
- Grayscale normalization
- CLAHE (Contrast Limited Adaptive Histogram Equalization)
- Histogram equalization for contrast enhancement

### CT Scans
- Z-score normalization
- Windowing for optimal visualization
- Clipping to standard deviation range

## Kaggle Dataset Integration

Supported datasets:
- `pankajjsh06/lung-cancer-data-v2`
- `ajoykumardas/lung-cancer-ct-scan-data`
- `kmader/lung-cancer-data`

To use Kaggle datasets:
1. Create Kaggle account
2. Download API credentials from account settings
3. Place `kaggle.json` in `~/.kaggle/`
4. Update dataset path in training script

## Disclaimer

This system is for educational and demonstration purposes only. It should NOT be used for actual medical diagnosis without proper clinical validation and approval from qualified medical professionals.

## License

Educational use only.
