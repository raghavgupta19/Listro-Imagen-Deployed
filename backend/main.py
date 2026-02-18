"""
Main Flask Application for Image Generation Service
Runs on a separate port from the Node.js backend
"""

from flask import Flask, jsonify
from flask_cors import CORS
from routes.generate_router import generate_bp
from routes.auth_router import auth_bp
import os

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Register blueprints
app.register_blueprint(generate_bp)
app.register_blueprint(auth_bp)

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Listro Imagen - Image Generation Service',
        'version': '1.0.0'
    })

# List available endpoints
@app.route('/api/endpoints', methods=['GET'])
def list_endpoints():
    """List all available API endpoints"""
    return jsonify({
        'endpoints': {
            'generation': {
                'single': 'POST /api/generate/:type',
                'batch': 'POST /api/generate/batch',
                'types': ['use_cases', 'key_ingredients', 'relevance_stats', 'marketing_quotes', 'comparison']
            },
            'categories': ['beauty', 'electronics', 'fashion', 'home_kitchen', 'sports', 'default'],
            'health': 'GET /health'
        }
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    port = int(os.environ.get('IMAGE_GEN_PORT', 5001))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print(f"""
    ╔══════════════════════════════════════════════════╗
    ║  🎨 Listro Imagen - Image Generation Service    ║
    ║  Running on http://localhost:{port}              ║
    ╚══════════════════════════════════════════════════╝
    
    Available Endpoints:
    • POST /api/generate/use_cases
    • POST /api/generate/key_ingredients
    • POST /api/generate/relevance_stats
    • POST /api/generate/marketing_quotes
    • POST /api/generate/comparison
    • POST /api/generate/batch
    • GET  /health
    • GET  /api/endpoints
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
