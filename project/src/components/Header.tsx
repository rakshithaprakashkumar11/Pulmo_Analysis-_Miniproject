import { Heart, AlertCircle } from 'lucide-react';

interface HeaderProps {
  backendStatus: 'connected' | 'disconnected' | 'loading';
}

export function Header({ backendStatus }: HeaderProps) {
  const statusColors = {
    connected: 'bg-green-100 text-green-800',
    disconnected: 'bg-red-100 text-red-800',
    loading: 'bg-yellow-100 text-yellow-800',
  };

  const statusText = {
    connected: 'Backend Connected',
    disconnected: 'Backend Offline',
    loading: 'Connecting...',
  };

  return (
    <header className="bg-white border-b border-gray-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-gradient-to-br from-blue-600 to-cyan-600 p-2 rounded-lg">
              <Heart className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">LungDetect AI</h1>
              <p className="text-sm text-gray-600">Medical Imaging Analysis System</p>
            </div>
          </div>

          <div className={`flex items-center gap-2 px-3 py-2 rounded-full text-sm font-medium ${statusColors[backendStatus]}`}>
            <div
              className={`w-2 h-2 rounded-full ${
                backendStatus === 'connected'
                  ? 'bg-green-600'
                  : backendStatus === 'disconnected'
                    ? 'bg-red-600'
                    : 'bg-yellow-600'
              }`}
            />
            {statusText[backendStatus]}
          </div>
        </div>
      </div>
    </header>
  );
}
