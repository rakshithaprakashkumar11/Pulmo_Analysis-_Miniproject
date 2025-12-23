export interface PredictionResult {
  prediction: {
    class: string;
    class_id: number;
    confidence: number;
    confidence_percentage: string;
  };
  image_type: string;
  file_name: string;
  timestamp: string;
  model_accuracy: number;
  disclaimer: string;
}

export interface ModelInfo {
  metrics: {
    accuracy: number;
    precision: number;
    recall: number;
    auc: number;
    loss: number;
  };
  dataset_info: {
    total_images: number;
    cancer_images: number;
    normal_images: number;
  };
  architecture: string;
  training_status: string;
}

export interface UploadState {
  isLoading: boolean;
  error: string | null;
  success: boolean;
  result: PredictionResult | null;
}

export interface PredictionHistory {
  id: string;
  image_filename: string;
  image_type: string;
  prediction_result: string;
  confidence_score: number;
  created_at: string;
}
