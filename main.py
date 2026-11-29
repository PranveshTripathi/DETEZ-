from flask import Flask
from flask_cors import CORS
from controller.user_control.user_controller import upload_bp
from controller.model_controller.model_runner import model_bp

app = Flask(__name__)
app.secret_key = "super_secret_key_123"


CORS(app)

app.register_blueprint(upload_bp)
app.register_blueprint(model_bp)

if __name__ == "__main__":
    app.run(debug=True, use_reloader = False, port=5000)



