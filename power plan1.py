import subprocess


def rename_power_plan(plan_guid, new_name):
    try:
        # Step 1: Rename the power plan
        rename_result = subprocess.run(
            f"powercfg /changename {plan_guid} \"{new_name}\"",
            capture_output=True,
            text=True,
            shell=True
        )
        if rename_result.returncode != 0:
            print(f"Error renaming the power plan: {rename_result.stderr}")
            return

        print(f"Power plan with GUID '{plan_guid}' renamed to '{new_name}' successfully.")

    except Exception as e:
        print("An error occurred:", e)


# Example usage
# GUID for 'Balanced' plan
balanced_plan_guid = "381b4222-f694-41f0-9685-ff5bb260df2e"  # GUID for Balanced plan
new_name = "Balanced"  # New name for the Balanced plan

# Run the function
rename_power_plan(balanced_plan_guid, new_name)
