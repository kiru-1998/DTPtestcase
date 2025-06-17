import subprocess
import sys
import time
import os
import json


def execute_with_admin_privileges(command, working_directory, json_file_name):
    try:
        os.chdir(working_directory)
        json_file_path = os.path.join(working_directory, json_file_name)
        if os.path.exists(json_file_path):
            try:
                os.remove(json_file_path)
                print(f"Old file '{json_file_path}' removed successfully.")
            except Exception as e:
                print(f"Error removing old file '{json_file_path}': {e}")
                sys.exit(1)

        executable = command[0]
        arguments = command[1:]

        subprocess.run(
            ["powershell", "-Command",
             f"Start-Process '{executable}' -ArgumentList {', '.join([f'\"{arg}\"' for arg in arguments])} -Verb runAs"],
            check=True, capture_output=True, text=True
        )
        print(f"Running command as Administrator: {command}")
        time.sleep(10)

        if os.path.exists(json_file_path):
            print(f"New file '{json_file_path}' created successfully.")
        else:
            print(f"Failure: New file '{json_file_path}' was NOT created.")
    except subprocess.CalledProcessError as e:
        print(f"Error executing command with admin rights: {e}")
        sys.exit(1)

working_directory = r"C:\Program Files\Dell\DTP\TestManager"

commands_to_run = [
    {
        "command": ["Dell.Instrumentation.TestManager.exe", "-n", "EppPowerData", "-1", "-j", "EppPowerData.json"],
        "output_file": "EppPowerData.json"
    }
]

for task in commands_to_run:
    execute_with_admin_privileges(task["command"], working_directory, task["output_file"])

# Keys to check for null values in JSON data
keys_to_check = {
    "EppPowerData": [
        "eppValue", "dynamicEppEnabled", "effectivePowerMode"
    ]
}

def check_for_null_values(json_data, category, output_file):
    print(f"\nChecking {category} fields for null values:")
    output_file.write(f"\nChecking {category} fields for null values:\n")

    null_found = False
    data_list = json_data.get("Data", [])

    if not data_list:
        print(f"No data found for category {category}.")
        output_file.write(f"No data found for category {category}.\n")
        return
    null_values = []

    for item in data_list:
        item_data = item.get("ItemData", {})

        # Check if "Processors" exists in ItemData and is an array
        processors = item_data.get("Processors", [])
        if not processors:
            print(f"No processors data found for category {category}.")
            output_file.write(f"No processors data found for category {category}.\n")
            continue

        # Check each processor for the keys of interest
        for processor in processors:
            for key in keys_to_check[category]:
                value = processor.get(key, None)

                if value is None or value == "":
                    # Record any null values found
                    null_values.append(f"{category} - {key}: NULL")

    # If any null values are found, print and log them
    if null_values:
        null_found = True
        for null_value in null_values:
            print(null_value)
            output_file.write(null_value + "\n")
    else:
        print(f"No null values found in {category}.")
        output_file.write(f"No null values found in {category}.\n")


# Function to process the JSON file and check for null values
def process_json_file(json_filename, category, output_file):
    if os.path.exists(json_filename):
        try:
            with open(json_filename, 'r', encoding='utf-8') as file:
                raw_data = file.read()

                # Debugging: print a preview of the raw file content
                print(f"Raw content of {json_filename}:\n{raw_data[:500]}...")

                # Find the division line and extract only the content after it
                json_start_index = raw_data.rfind("===== I am division line =====")

                # If no division line found, handle this case
                if json_start_index == -1:
                    print(f"Error: Could not find the division line in {json_filename}.")
                    output_file.write(f"Error: Could not find the division line in {json_filename}.\n")
                    return

                # Extract the valid JSON data, ensuring there is no extra content after it
                json_data = raw_data[json_start_index + len("===== I am division line ====="):].strip()

                # Remove any trailing content that could interfere with JSON parsing
                json_data = json_data.split("\n")[0]  # Keep only the first line after the division line

                if json_data:
                    try:
                        data = json.loads(json_data)  # Try parsing the extracted JSON
                        check_for_null_values(data, category, output_file)
                    except json.JSONDecodeError as e:
                        print(f"Error: Invalid JSON in {json_filename}. {e}")
                        output_file.write(f"Error: Invalid JSON in {json_filename}. {e}\n")
                else:
                    print(f"Error: No valid JSON found in {json_filename}.")
                    output_file.write(f"Error: No valid JSON found in {json_filename}.\n")
        except Exception as e:
            print(f"Error opening {json_filename}: {e}")
            output_file.write(f"Error opening {json_filename}: {e}\n")
    else:
        print(f"Error: {json_filename} does not exist.")
        output_file.write(f"Error: {json_filename} does not exist.\n")


# List of JSON files to check, along with their respective categories
json_files_to_check = {
    "EppPowerData.json": "EppPowerData"
}

# Output file where the results will be logged
output_file_path = r"C:\Program Files\Dell\DTP\TestManager\EppPowerData_json_check_results.txt"

# Open the output file for writing results
with open(output_file_path, "w") as output_file:
    for json_file, category in json_files_to_check.items():
        json_file_path = os.path.join(working_directory, json_file)
        process_json_file(json_file_path, category, output_file)

print("\nNull value check completed. Results written to EppPowerData_json_check_results.txt.")
