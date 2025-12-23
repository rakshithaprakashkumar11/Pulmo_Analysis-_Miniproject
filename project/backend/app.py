import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import logging

load_dotenv()

from api.routes import api_bp

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)

    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    app.config['UPLOAD_FOLDER'] = 'backend/uploads'

    CORS(app, resources={r"/api/*": {
        "origins": ["localhost:5173", "localhost:3000", "http://localhost:5173", "http://localhost:3000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }})

    app.register_blueprint(api_bp)

    @app.route('/health', methods=['GET'])
    def health():
        return jsonify({
            'status': 'running',
            'service': 'Lung Cancer Detection API',
            'version': '1.0.0'
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    logger.info("Flask app created successfully")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
