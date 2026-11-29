import json
import os
import pandas as pd

# Path relative to project root
UPLOADS_FOLDER = "uploads"


def process_json_files():
    if not os.path.exists(UPLOADS_FOLDER):
        return

    for file_name in os.listdir(UPLOADS_FOLDER):
        if file_name.endswith(".json"):
            json_path = os.path.join(UPLOADS_FOLDER, file_name)
            base_name = os.path.splitext(file_name)[0]
            csv_path = os.path.join(UPLOADS_FOLDER, f"{base_name}.csv")

            # Check if CSV already exists
            if os.path.exists(csv_path):
                continue

            try:
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                df = pd.json_normalize(data)
                df.to_csv(csv_path, index=False)
                print(f"Successfully converted: {file_name} -> {base_name}.csv")

            except Exception as e:
                print(f"Error converting {file_name}: {e}")


if __name__ == "__main__":
    process_json_files()