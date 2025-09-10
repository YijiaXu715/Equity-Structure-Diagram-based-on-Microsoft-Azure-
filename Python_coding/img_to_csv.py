import os
import requests
import time
import csv
import re

# Azure Form Recognizer endpoint and key
endpoint = "https://yijia42.cognitiveservices.azure.com/"
subscription_key = 'ba488ce0f275463888bc400df098c728'

# URL for Form Recognizer's layout analysis
analyze_url = endpoint + "/formrecognizer/v2.1/layout/analyze"
# Directory containing the images of tables
image_dir = "images/603682"

# Headers for the POST request
headers = {
    "Ocp-Apim-Subscription-Key": subscription_key,
    "Content-Type": "application/octet-stream",
}

# List to store the data for CSV
csv_data = []

# Process each image in the directory
for image_name in sorted(os.listdir(image_dir)):
    image_path = os.path.join(image_dir, image_name)
    with open(image_path, "rb") as image_data:
        print(f"Processing {image_name}...")
        response = requests.post(analyze_url, headers=headers, data=image_data)
        response.raise_for_status()

        # Extracting operation ID for the analysis operation
        operation_url = response.headers["Operation-Location"]

        # Polling for the analysis result
        analysis = {}
        while "analyzeResult" not in analysis:
            response_final = requests.get(operation_url, headers=headers)
            analysis = response_final.json()
            print("Waiting for result...")
            time.sleep(1)

        # Extract and store the tables from the result
        if "analyzeResult" in analysis:
            analyze_result = analysis["analyzeResult"]
            if "pageResults" in analyze_result:
                for page in analyze_result["pageResults"]:
                    for table in page.get("tables", []):
                        for cell in table["cells"]:
                            # Process text to remove extra spaces potentially caused by new lines
                            cell_text = re.sub(r'(?<=\w) (\w)', r'\1', cell['text'])
                            cell_text = re.sub(r'(\w) ', r'\1', cell_text)
                            cell_text = ' '.join(cell_text.split())
                            csv_data.append([image_name, page['page'], cell['rowIndex'], cell['columnIndex'], cell_text])
            else:
                print("No tables found.")
        else:
            print("No analyze result found.")

# Writing the data to a CSV file
csv_file = "output.csv"
with open(csv_file, 'w', newline='', encoding='utf-8') as file:
    writer = csv.writer(file)
    writer.writerow(['Image Name', 'Page Number', 'Row', 'Column', 'Text'])
    writer.writerows(csv_data)

print(f"Data has been written to {csv_file}")
