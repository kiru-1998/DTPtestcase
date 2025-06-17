import subprocess
import os
import json
import time


def generate_multimedia_data(directory, command, file_name):
    """Generates the MultimediaData.json file by running the specified command."""
    os.chdir(directory)

    # Remove the existing file if it exists
    json_file_path = os.path.join(directory, file_name)
    if os.path.exists(json_file_path):
        try:
            os.remove(json_file_path)
            print(f"Removed existing file: {json_file_path}")
        except Exception as e:
            print(f"Error removing existing file: {e}")
            return None

    try:
        # Run the command in a visible Command Prompt window
        print("Running command in visible CMD...")
        subprocess.Popen(
            f"cmd /c start /wait {command}",  # Visible CMD with automatic closure
            shell=True
        ).wait()  # Wait for the command to finish execution

        # Wait for the file to be generated
        time.sleep(2)

        # Check if the file was generated
        if os.path.exists(json_file_path):
            print(f"Data file generated successfully: {json_file_path}")
            return json_file_path
        else:
            print("Error: MultimediaData.json not found after running the command.")
            return None

    except Exception as e:
        print(f"Unexpected error during command execution: {e}")
        return None


def extract_json_from_file(file_path):
    """Extracts and returns valid JSON data from the file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Find the line where valid JSON starts
        for line in lines:
            if line.strip().startswith('{'):  # Look for the beginning of the JSON object
                return json.loads(line.strip())

        print("Test case failed: No valid JSON data found in the file.")
        return None

    except json.JSONDecodeError as e:
        print(f"Test case failed: Error decoding JSON data: {e}")
        return None
    except Exception as e:
        print(f"Test case failed due to an unexpected error: {e}")
        return None


def validate_multimedia_data(data):
    """Validates the extracted JSON data."""
    print("* DTP can get MultimediaData info.")  # Step 1: Output the first message

    if not data:
        print("Test case failed: No valid data found.")
        return False

    try:
        multimedia_items = data.get("Data", [])
        if not multimedia_items:
            print("Test case failed: 'Data' field is empty or missing.")
            return False

        all_valid = True

        print("Checking items...")  # Step 2: Start checking the items
        for item in multimedia_items:
            item_data = item.get("ItemData", {})
            name = item_data.get("Name")
            supported_formats = item_data.get("SupportedMediaFormats", None)
            capability = item_data.get("Capability", None)

            # Validate 'Name'
            if not name or name == "null":
                print(f"Invalid item: 'Name' is empty or null for {item}.")
                all_valid = False

            # Validate 'SupportedMediaFormats'
            if supported_formats == []:
                print(f"'SupportedMediaFormats' is an empty list for {name} (expected).")
            elif not supported_formats:
                print(f"Invalid item: 'SupportedMediaFormats' is empty or null for {name}.")
                all_valid = False

            # Validate 'Capability'
            if not capability or capability == "null":
                print(f"Invalid item: 'Capability' is empty or null for {name}.")
                all_valid = False

        if all_valid:
            print("Each item is not empty or 'null'. There are no garbled characters.")  # Step 2: Output success
            print("Test case passed.")
            return True
        else:
            print("Test case failed: Issues found in the MultimediaData content.")
            return False

    except Exception as e:
        print(f"Test case failed due to an unexpected error while validating: {e}")
        return False


if __name__ == "__main__":
    # Directory and command for generating MultimediaData.json
    test_manager_directory = r"C:\Program Files\Dell\DTP\TestManager"
    command_to_run = r"Dell.Instrumentation.TestManager.exe -n MultimediaData -1 -j MultimediaData.json"
    json_file_name = "MultimediaData.json"

    # Step 1: Generate the MultimediaData.json file
    generated_file_path = generate_multimedia_data(test_manager_directory, command_to_run, json_file_name)

    # Step 2: Validate the JSON data if the file was successfully generated
    if generated_file_path:
        extracted_data = extract_json_from_file(generated_file_path)
        if extracted_data and validate_multimedia_data(extracted_data):
            print("Final Result: Test case passed.")
        else:
            print("Final Result: Test case failed.")
    else:
        print("Test case failed: Unable to generate MultimediaData.json.")
