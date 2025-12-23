import { PredictionResult, ModelInfo } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

export const apiService = {
  async checkHealth(): Promise<{ status: string }> {
    const response = await fetch(`${API_BASE_URL}/health`);
    if (!response.ok) throw new Error('Backend health check failed');
    return response.json();
  },

  async getModelInfo(): Promise<ModelInfo> {
    const response = await fetch(`${API_BASE_URL}/model/info`);
    if (!response.ok) throw new Error('Failed to fetch model info');
    return response.json();
  },

  async predictImage(
    file: File,
    imageType: 'xray' | 'ct_scan' = 'xray'
  ): Promise<PredictionResult> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('image_type', imageType);

    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Prediction failed');
    }

    return response.json();
  },

  async getDatasetInfo() {
    const response = await fetch(`${API_BASE_URL}/dataset/info`);
    if (!response.ok) throw new Error('Failed to fetch dataset info');
    return response.json();
  },
};
