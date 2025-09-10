from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from api.alerts import alerts_bp
from api.predictions import predictions_bp
from api.graph import graph_bp

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Enable CORS for frontend communication
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(alerts_bp, url_prefix='/api/alerts')
    app.register_blueprint(predictions_bp, url_prefix='/api/predictions')
    app.register_blueprint(graph_bp, url_prefix='/api/graph')
    
    @app.route('/')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'message': 'Infrastructure Alert Analyzer API is running'
        })
    
    @app.route('/api/health')
    def api_health():
        return jsonify({
            'status': 'healthy',
            'version': '1.0.0',
            'services': {
                'alerts': 'active',
                'predictions': 'active',
                'graph_analysis': 'active'
            }
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
