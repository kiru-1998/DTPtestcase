import subprocess
import re

def create_power_plan(base_plan, custom_plan_name, display_timeout, sleep_timeout):
    try:
        # Step 1: Duplicate the base power plan to create a new one
        result = subprocess.run(
            f"powercfg /duplicatescheme {base_plan}",
            capture_output=True,
            text=True,
            shell=True
        )
        if result.returncode != 0:
            print("Error duplicating the base power plan:", result.stderr)
            return

        # Extract GUID from the output using a regular expression
        match = re.search(r"Power Scheme GUID: ([\w-]+)", result.stdout)
        if not match:
            print("Failed to extract GUID from output:", result.stdout)
            return

        new_plan_guid = match.group(1)
        print(f"New power plan created with GUID: {new_plan_guid}")

        # Step 2: Rename the power plan
        rename_result = subprocess.run(
            f"powercfg /changename {new_plan_guid} \"{custom_plan_name}\"",
            capture_output=True,
            text=True,
            shell=True
        )
        if rename_result.returncode != 0:
            print("Error renaming the power plan:", rename_result.stderr)
            return

        # Step 3: Set display timeout
        subprocess.run(
            f"powercfg /change -monitor-timeout-ac {display_timeout}",
            shell=True
        )
        subprocess.run(
            f"powercfg /change -monitor-timeout-dc {display_timeout}",
            shell=True
        )

        # Step 4: Set sleep timeout
        subprocess.run(
            f"powercfg /change -standby-timeout-ac {sleep_timeout}",
            shell=True
        )
        subprocess.run(
            f"powercfg /change -standby-timeout-dc {sleep_timeout}",
            shell=True
        )

        # Step 5: Set the new power plan as active
        activate_result = subprocess.run(
            f"powercfg /setactive {new_plan_guid}",
            capture_output=True,
            text=True,
            shell=True
        )
        if activate_result.returncode != 0:
            print("Error activating the power plan:", activate_result.stderr)
            return

        print(f"Power plan '{custom_plan_name}' created and activated successfully.")

    except Exception as e:
        print("An error occurred:", e)


# Example usage
# Base plans: Balanced: 381b4222-f694-41f0-9685-ff5bb260df2e, Power Saver: a1841308-3541-4fab-bc81-f71556f20b4a, High Performance: 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c
base_plan_guid = "381b4222-f694-41f0-9685-ff5bb260df2e"  # GUID for 'Balanced' plan
custom_plan_name = "My Custom Plan 3"
display_timeout_minutes = 5  # Minutes
sleep_timeout_minutes = 10  # Minutes

# Run the function
create_power_plan(base_plan_guid, custom_plan_name, display_timeout_minutes, sleep_timeout_minutes)
