import { useState, useEffect } from 'react';
import { apiService } from '../services/api';
import { ModelInfo } from '../types';

export function useModelInfo() {
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchModelInfo = async () => {
      try {
        setIsLoading(true);
        const info = await apiService.getModelInfo();
        setModelInfo(info);
        setError(null);
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Failed to load model info';
        setError(errorMessage);
        setModelInfo(null);
      } finally {
        setIsLoading(false);
      }
    };

    fetchModelInfo();
  }, []);

  return { modelInfo, isLoading, error };
}
