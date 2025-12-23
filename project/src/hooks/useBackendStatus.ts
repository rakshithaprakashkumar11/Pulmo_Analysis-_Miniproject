import { useState, useEffect } from 'react';
import { apiService } from '../services/api';

export function useBackendStatus() {
  const [status, setStatus] = useState<'connected' | 'disconnected' | 'loading'>('loading');

  useEffect(() => {
    const checkStatus = async () => {
      try {
        await apiService.checkHealth();
        setStatus('connected');
      } catch {
        setStatus('disconnected');
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 30000);

    return () => clearInterval(interval);
  }, []);

  return status;
}
