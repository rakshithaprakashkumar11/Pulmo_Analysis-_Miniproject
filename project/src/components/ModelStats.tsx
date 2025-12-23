import { BarChart3, Brain, TrendingUp } from 'lucide-react';
import { ModelInfo } from '../types';

interface ModelStatsProps {
  modelInfo: ModelInfo | null;
  isLoading: boolean;
}

export function ModelStats({ modelInfo, isLoading }: ModelStatsProps) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="bg-gradient-to-br from-gray-200 to-gray-300 rounded-lg h-32 animate-pulse"
          />
        ))}
      </div>
    );
  }

  if (!modelInfo) {
    return null;
  }

  const metrics = [
    {
      label: 'Accuracy',
      value: `${(modelInfo.metrics.accuracy * 100).toFixed(1)}%`,
      icon: TrendingUp,
      color: 'from-green-500 to-emerald-600',
    },
    {
      label: 'Precision',
      value: `${(modelInfo.metrics.precision * 100).toFixed(1)}%`,
      icon: BarChart3,
      color: 'from-blue-500 to-cyan-600',
    },
    {
      label: 'Recall',
      value: `${(modelInfo.metrics.recall * 100).toFixed(1)}%`,
      icon: Brain,
      color: 'from-purple-500 to-indigo-600',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {metrics.map((metric) => {
          const Icon = metric.icon;
          return (
            <div
              key={metric.label}
              className={`bg-gradient-to-br ${metric.color} rounded-lg p-6 text-white shadow-lg hover:shadow-xl transition-shadow`}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-white text-opacity-80 text-sm mb-1">{metric.label}</p>
                  <p className="text-3xl font-bold">{metric.value}</p>
                </div>
                <Icon className="w-8 h-8 opacity-80" />
              </div>
            </div>
          );
        })}
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Model Architecture</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Architecture</span>
            <span className="font-medium text-gray-900">{modelInfo.architecture}</span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Training Status</span>
            <span className="inline-block px-2 py-1 bg-green-100 text-green-800 rounded text-xs font-medium">
              {modelInfo.training_status}
            </span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">AUC Score</span>
            <span className="font-medium text-gray-900">{modelInfo.metrics.auc.toFixed(3)}</span>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Training Dataset</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Total Images</span>
            <span className="font-medium text-gray-900">
              {modelInfo.dataset_info.total_images}
            </span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Cancer Images</span>
            <span className="font-medium text-red-600">
              {modelInfo.dataset_info.cancer_images}
            </span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Normal Images</span>
            <span className="font-medium text-green-600">
              {modelInfo.dataset_info.normal_images}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
