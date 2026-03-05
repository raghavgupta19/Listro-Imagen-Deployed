"""
Main Flask App for Listro Imagen Backend
----------------------------------------
Loads blueprints, configures CORS, and starts server.
"""

from flask import Flask, jsonify
from flask_cors import CORS
import logging

from routes.generate import generate_bp
from routes.generate_image_only import generate_image_only_bp

def create_app():
    # Initialize Flask app
    app = Flask(__name__)

    # Allow all CORS - services are now public
    CORS(app, 
         origins='*',
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
         allow_headers=['Content-Type', 'Authorization'],
         supports_credentials=False)

    # Logging
    logging.basicConfig(level=logging.INFO)

    # Register blueprints
    # generate_image_only already has /api/ in its route definitions
    # generate needs /api prefix since its routes don't include it
    app.register_blueprint(generate_bp, url_prefix="/api")
    app.register_blueprint(generate_image_only_bp)

    # Health check
    @app.route("/health")
    def health():
        return jsonify({"status": "Listro Imagen Backend Running"}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=7001, debug=True)
