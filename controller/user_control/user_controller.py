from flask import request, jsonify, Blueprint
import os
from werkzeug.utils import secure_filename
from intermediate.file_mediator import MiddleMan, MiddleManViewer
import traceback

upload_bp = Blueprint('upload', __name__)

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)



"""
        API: JSON File Upload Handler
        
        Description:
            This API receives a JSON file from the client, stores it on the server,
            and forwards the file for further processing.
        
        Functionality:
            - Extracts the uploaded file from the request
            - Secures and saves the file to the designated upload directory
            - Passes the file path to the processing layer (MiddleMan)
        
        Output:
            Returns the response generated after processing the uploaded file.
"""
@upload_bp.route('/json_uploader', methods=['POST'])
def upload_json():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400

        if not file.filename.endswith('.json'):
            return jsonify({"error": "Only JSON files allowed"}), 400

        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)

        file.save(file_path)

        return MiddleMan().ping(file_path)

    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


"""
        API: Fetch Table Columns
        
        Description:
            This API retrieves all column names from the specified table.
        
        Functionality:
            - Connects to the data source or database
            - Extracts the complete list of columns associated with the table
        
        Output:
            Returns a structured list of column names via the API response,
            which can be used for further processing or frontend display.
"""
@upload_bp.route('/get_column_names', methods=['GET'])
def _column_fetcher():
    try:
        MiddleMan().get_column_list()
        return MiddleMan().get_columns()
    except Exception as e:
        print(f"{traceback.format_exc()} and Exception: {e}")


""" 
        API: Correlation Matrix Generator
        
        Description:
        This API retrieves all relevant column values from the given DataFrame
        and computes their correlation to generate a heatmap (correlation matrix).
        
        Functionality:
        - Extracts numerical columns from the dataset
        - Computes pairwise correlation between columns
        - Prepares data suitable for heatmap visualization
        
        Output:
        The computed correlation matrix is returned via the API response,
        which is then rendered as a heatmap (correlation matrix) on the frontend.
"""
@upload_bp.route('/num_correlation_matrix', methods=['GET'])
def num_matrix():
    try:
        result = MiddleManViewer().num_correlation_matrix_returner()

        if result is None:
            return jsonify({"status": "error"}), 500

        return jsonify({
            "correlation_matrix": result.to_dict()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@upload_bp.route('/cat_correlation_matrix', methods=['GET'])
def cat_matrix():
    try:
        result = MiddleManViewer().cat_correlation_matrix_returner()

        if result is None:
            return jsonify({"status": "error"}), 500

        return jsonify({
            "correlation_matrix": result.to_dict()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@upload_bp.route('/columns_processing', methods=['POST'])
def process_features():
    try:
        from intermediate.file_mediator import MiddleManProcess

        data = request.get_json()

        print("Received JSON:", data)

        selected_columns = data.get("columns", [])
        print("Controller received:", selected_columns)

        if not selected_columns:
            return jsonify({
                "status": "error",
                "message": "No columns selected"
            }), 400

        result = MiddleManProcess().processed_column_returner(
            selected_columns
        )

        return result

    except Exception as e:
        print("Controller Error:", e)

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@upload_bp.route('/target_reflector', methods=['GET'])
def target_reflector():
    try:
        mediator = MiddleMan()

        all_columns = mediator.get_column_list()
        selected_columns = mediator.get_selected_columns()

        print("All Columns :", all_columns)
        print("Selected Columns :", selected_columns)

        target_columns = [
            col for col in all_columns
            if col not in selected_columns
        ]

        print("Target Columns :", target_columns)

        return jsonify({
            "status": "success",
            "target_columns": target_columns
        }), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
