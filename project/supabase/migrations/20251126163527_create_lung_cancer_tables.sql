/*
  # Create lung cancer prediction tracking tables

  1. New Tables
    - `predictions`
      - `id` (uuid, primary key)
      - `user_id` (uuid, foreign key to auth.users)
      - `image_filename` (text)
      - `image_type` (text - 'xray' or 'ct_scan')
      - `prediction_result` (text - 'cancer' or 'normal')
      - `confidence_score` (float)
      - `model_accuracy` (float)
      - `created_at` (timestamp)
    
    - `prediction_history`
      - `id` (uuid, primary key)
      - `user_id` (uuid, foreign key to auth.users)
      - `total_predictions` (integer)
      - `cancer_detections` (integer)
      - `average_confidence` (float)
      - `last_prediction_date` (timestamp)
      - `updated_at` (timestamp)

  2. Security
    - Enable RLS on both tables
    - Users can only view their own predictions
    - Authenticated users can create new predictions

  3. Indexes
    - Index on user_id and created_at for efficient querying
*/

CREATE TABLE IF NOT EXISTS predictions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
  image_filename text NOT NULL,
  image_type text NOT NULL CHECK (image_type IN ('xray', 'ct_scan')),
  prediction_result text NOT NULL CHECK (prediction_result IN ('cancer', 'normal')),
  confidence_score float NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 1),
  model_accuracy float DEFAULT 0.95,
  created_at timestamptz DEFAULT now(),
  CONSTRAINT valid_confidence CHECK (confidence_score >= 0 AND confidence_score <= 1)
);

CREATE TABLE IF NOT EXISTS prediction_history (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL UNIQUE,
  total_predictions integer DEFAULT 0,
  cancer_detections integer DEFAULT 0,
  average_confidence float DEFAULT 0,
  last_prediction_date timestamptz,
  updated_at timestamptz DEFAULT now()
);

ALTER TABLE predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE prediction_history ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own predictions"
  ON predictions FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can create predictions"
  ON predictions FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can view own prediction history"
  ON prediction_history FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can update own prediction history"
  ON prediction_history FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

CREATE INDEX idx_predictions_user_date ON predictions(user_id, created_at DESC);
CREATE INDEX idx_predictions_result ON predictions(prediction_result);
CREATE INDEX idx_prediction_history_user ON prediction_history(user_id);
