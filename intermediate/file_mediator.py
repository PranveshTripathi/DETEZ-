import json
from flask import jsonify

"""
        Class: MiddleMan
        
        Description:
            Acts as an intermediary layer between the API and the database model.
            It handles data processing logic and delegates database operations
            to the underlying data access layer (Treasure model).
        
        Responsibilities:
            - Process incoming JSON data from uploaded files
            - Insert structured data into the database
            - Retrieve metadata such as column names from stored records
"""

class MiddleMan:
    def __init__(self):
        from model.DB.entry import Treasure
        self.table = Treasure()

    """
            Method: ping
    
            Description:
                Processes the uploaded JSON file by reading its content
                and inserting the extracted data into the database.
    
            Functionality:
                - Loads JSON data from the provided file path
                - Passes the parsed data to the database layer for insertion
    
            Output:
                Returns a success response after data insertion,
                or an error response if the JSON format is invalid.
    """

    def ping(self, file_path):
        try:
            with open(file_path, encoding="utf-8") as file:
                file_data = json.load(file)

        except json.JSONDecodeError as e:
            return jsonify({
                "status": "error",
                "message": "Invalid JSON format",
                "details": str(e)
            }), 400

        if isinstance(file_data, list):
            self.table.insert_data(file_data)
        else:
            self.table.insert_data(file_data)

        return jsonify({
            "status": "success",
            "data": "Data inserted successfully"
        }), 200

    """
            Method: get_columns
        
            Description:
                Retrieves the column names from a sample record
                in the database collection.
        
            Functionality:
                - Fetches a single record from the database
                - Extracts all keys to represent column names
        
            Output:
                Returns a list of column names if data exists,
                otherwise returns a fallback success response.
    """

    def get_columns(self):
        sample = self.table.find_one()

        if sample:
            columns = list(sample.keys())
            return jsonify({"columns": columns})

        return jsonify({
            "status": "success",
            "columns": "Column Fetch Successfully"
        }), 200


    def get_column_list(self):
        sample = self.table.find_one()

        if sample:
            return list(sample.keys())

        return []

    @staticmethod
    def get_selected_columns():
        from intermediate.file_mediator import MiddleManProcess
        return MiddleManProcess.selected_columns


"""
        Class: MiddleManViewer
        
        Description:
            Extends the MiddleMan class to provide data visualization-specific
            operations. It focuses on analytical processing of stored data.
        
        Responsibilities:
            - Inherit database interaction capabilities from MiddleMan
            - Perform higher-level data analysis for visualization purposes
"""
class MiddleManViewer(MiddleMan):
    def __init__(self):
        super().__init__()

    def num_correlation_matrix_returner(self):
        from intermediate.service.correlation_logic import CorrelationLogic
        table_data = self.table.get_all_data()
        return CorrelationLogic.find_num_correlation(table_data)

    def cat_correlation_matrix_returner(self):
        from intermediate.service.correlation_logic import CorrelationLogic
        table_data = self.table.get_all_data()
        return CorrelationLogic.find_cat_correlation(table_data)


class MiddleManProcess(MiddleMan):
    def __init__(self):
        super().__init__()

    def processed_column_returner(self, columns):
        try:
            MiddleManProcess.selected_columns = columns
            print("Mediator received:", columns)

            # DO NOT DO: columns = []

            projection = {col: 1 for col in columns}
            projection["_id"] = 0

            docs = list(
                self.table.find({}, projection)
            )

            print("Mongo Documents:", docs)

            if not docs:
                return jsonify({
                    "status": "error",
                    "message": "No data found"
                }), 404

            from pandas import DataFrame

            df = DataFrame(docs)

            print("DataFrame:")
            print(df.head())

            from intermediate.service.FunColl import Pipeline

            transformed_df = Pipeline.preprocess_pipeline(df)

            transformed_columns = (
                transformed_df.columns.tolist()
                if transformed_df is not None
                else df.columns.tolist()
            )

            return jsonify({
                "status": "success",
                "transformed_columns": transformed_columns
            }), 200

        except Exception as e:
            print("Mediator Error:", e)

            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500
