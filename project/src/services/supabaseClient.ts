import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error('Missing Supabase environment variables');
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

export const supabaseService = {
  async savePrediction(
    userId: string,
    imageFilename: string,
    imageType: string,
    predictionResult: string,
    confidenceScore: number
  ) {
    const { data, error } = await supabase
      .from('predictions')
      .insert([
        {
          user_id: userId,
          image_filename: imageFilename,
          image_type: imageType,
          prediction_result: predictionResult,
          confidence_score: confidenceScore,
          model_accuracy: 0.95,
        },
      ])
      .select();

    if (error) throw new Error(error.message);
    return data;
  },

  async getPredictionHistory(userId: string) {
    const { data, error } = await supabase
      .from('predictions')
      .select('*')
      .eq('user_id', userId)
      .order('created_at', { ascending: false });

    if (error) throw new Error(error.message);
    return data;
  },

  async updatePredictionHistory(userId: string, stats: {
    total_predictions: number;
    cancer_detections: number;
    average_confidence: number;
  }) {
    const { data, error } = await supabase
      .from('prediction_history')
      .upsert([
        {
          user_id: userId,
          ...stats,
          last_prediction_date: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        },
      ])
      .select();

    if (error) throw new Error(error.message);
    return data;
  },

  async getPredictionStats(userId: string) {
    const { data, error } = await supabase
      .from('prediction_history')
      .select('*')
      .eq('user_id', userId)
      .maybeSingle();

    if (error) throw new Error(error.message);
    return data;
  },
};
