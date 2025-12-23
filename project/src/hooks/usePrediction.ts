import { useState, useCallback } from 'react';
import { apiService } from '../services/api';
import { supabaseService, supabase } from '../services/supabaseClient';
import { PredictionResult, UploadState } from '../types';

export function usePrediction() {
  const [state, setState] = useState<UploadState>({
    isLoading: false,
    error: null,
    success: false,
    result: null,
  });

  const predict = useCallback(async (file: File, imageType: string) => {
    setState({ isLoading: true, error: null, success: false, result: null });

    try {
      const result = await apiService.predictImage(file, imageType as 'xray' | 'ct_scan');

      const user = await supabase.auth.getUser();

      if (user.data.user) {
        const predictionLabel = result.prediction.class_id === 1 ? 'cancer' : 'normal';

        await supabaseService.savePrediction(
          user.data.user.id,
          result.file_name,
          imageType,
          predictionLabel,
          result.prediction.confidence
        );

        const predictions = await supabaseService.getPredictionHistory(user.data.user.id);
        const cancerCount = predictions.filter((p) => p.prediction_result === 'cancer').length;
        const avgConfidence =
          predictions.reduce((sum, p) => sum + p.confidence_score, 0) / predictions.length;

        await supabaseService.updatePredictionHistory(user.data.user.id, {
          total_predictions: predictions.length,
          cancer_detections: cancerCount,
          average_confidence: avgConfidence,
        });
      }

      setState({
        isLoading: false,
        error: null,
        success: true,
        result,
      });
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Prediction failed';
      setState({
        isLoading: false,
        error: errorMessage,
        success: false,
        result: null,
      });
    }
  }, []);

  return { ...state, predict };
}
