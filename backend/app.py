"""
Main Flask App for Listro Imagen Backend
----------------------------------------
Loads blueprints, configures CORS, and starts server.
"""

from flask import Flask, jsonify
from flask_cors import CORS
import logging

from routes.generate import generate_bp

def create_app():
    # Initialize Flask app
    app = Flask(__name__)

    # Allow all CORS (frontend on :8000 will call this)
    CORS(app)

    # Logging
    logging.basicConfig(level=logging.INFO)

    # Register blueprints
    app.register_blueprint(generate_bp, url_prefix="/api")

    # Health check
    @app.route("/health")
    def health():
        return jsonify({"status": "Listro Imagen Backend Running"}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=7001, debug=True)
