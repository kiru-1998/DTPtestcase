import subprocess
import os
import json
import time


def generate_data_file(directory, command, file_name):
    """Generates the data file by running the specified command."""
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
            print("Error: EppPowerData.json not found after running the command.")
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


def validate_epp_power_data(data):
    """Validates the extracted JSON data for EppPowerData."""
    print("* DTP can get EppPowerData info.")  # Step 1: Output the first message

    if not data:
        print("Test case failed: No valid data found.")
        return False

    try:
        epp_items = data.get("Data", [])
        if not epp_items:
            print("Test case failed: 'Data' field is empty or missing.")
            return False

        all_valid = True

        print("Checking items...")  # Start checking the items
        for item in epp_items:
            item_data = item.get("ItemData", {})
            epp_value = item_data.get("eppValue", None)
            dynamic_epp_enabled = item_data.get("dynamicEppEnabled", None)
            effective_power_mode = item_data.get("effectivePowerMode", None)

            # Validate 'eppValue'
            if epp_value is None:
                print(f"Invalid item: 'eppValue' is empty or null for {item}.")
                all_valid = False

            # Validate 'dynamicEppEnabled'
            if dynamic_epp_enabled is None:
                print(f"Invalid item: 'dynamicEppEnabled' is empty or null for {item}.")
                all_valid = False

            # Validate 'effectivePowerMode'
            if not effective_power_mode or effective_power_mode == "null":
                print(f"Invalid item: 'effectivePowerMode' is empty or null for {item}.")
                all_valid = False

        if all_valid:
            print("DTP can get correct data. Each item is not empty, and results have no garbled values.")  # Success
            print("Test case passed.")
            return True
        else:
            print("Test case failed: Issues found in the EppPowerData content.")
            return False

    except Exception as e:
        print(f"Test case failed due to an unexpected error while validating: {e}")
        return False


if __name__ == "__main__":
    # Directory and command for generating EppPowerData.json
    test_manager_directory = r"C:\Program Files\Dell\DTP\TestManager"
    command_to_run = r"Dell.Instrumentation.TestManager.exe -1 -n EppPowerData -j EppPowerData.json"
    json_file_name = "EppPowerData.json"

    # Step 1: Generate the EppPowerData.json file
    generated_file_path = generate_data_file(test_manager_directory, command_to_run, json_file_name)

    # Step 2: Validate the JSON data if the file was successfully generated
    if generated_file_path:
        extracted_data = extract_json_from_file(generated_file_path)
        if extracted_data and validate_epp_power_data(extracted_data):
            print("Final Result: Test case passed.")
        else:
            print("Final Result: Test case failed.")
    else:
        print("Test case failed: Unable to generate EppPowerData.json.")
