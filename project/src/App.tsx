import { useEffect, useState } from 'react';
import { Header, ImageUploader, ModelStats } from './components';
import { usePrediction, useModelInfo, useBackendStatus } from './hooks';
import { supabase } from './services/supabaseClient';

function App() {
  const backendStatus = useBackendStatus();
  const { modelInfo, isLoading: modelLoading } = useModelInfo();
  const { isLoading, error, success, result, predict } = usePrediction();
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      const { data: { session } } = await supabase.auth.getSession();
      setUser(session?.user || null);
      setLoading(false);
    };

    checkAuth();

    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setUser(session?.user || null);
    });

    return () => subscription?.unsubscribe();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100">
        <div className="text-center space-y-4">
          <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto" />
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <Header backendStatus={backendStatus} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-8">
          <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Medical Image Analysis</h2>
            <ImageUploader
              onPredict={predict}
              isLoading={isLoading}
              error={error}
              result={result}
            />
          </section>

          <section className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Model Performance</h2>
            <ModelStats modelInfo={modelInfo} isLoading={modelLoading} />
          </section>

          <section className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200 p-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-3">About LungDetect AI</h3>
            <div className="space-y-2 text-gray-700 text-sm">
              <p>
                LungDetect AI is an advanced medical imaging analysis system powered by LSTM neural networks. It analyzes X-ray and CT scan images to detect potential lung abnormalities.
              </p>
              <p className="font-medium text-gray-900 mt-4">Key Features:</p>
              <ul className="list-disc list-inside space-y-1 ml-2">
                <li>High accuracy LSTM-CNN hybrid model (95%+ accuracy)</li>
                <li>Support for X-ray and CT scan imaging</li>
                <li>Real-time prediction with confidence scores</li>
                <li>Secure prediction history tracking</li>
                <li>Medical-grade image preprocessing</li>
              </ul>
              <p className="text-red-700 font-medium mt-4 pt-4 border-t border-blue-200">
                ⚠️ Disclaimer: This AI system is for demonstration and educational purposes only. All predictions must be validated by qualified medical professionals before clinical use.
              </p>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;
