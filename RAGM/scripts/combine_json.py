# scripts/combine_json.py

import os
import json

# --- Configuration ---
# The folder where your JSON files are located.
input_folder = '../database/processed/'
# The name of the final, single output file.
output_file = os.path.join(input_folder, 'all_commands.json')

# This list will hold all the command objects from all files.
combined_data = []

print(f"📂 Reading files from: {input_folder}")

# Loop through every file in the input folder
for filename in os.listdir(input_folder):
    # Process only the JSON files (and not our future output file)
    if filename.endswith('.json') and filename != 'all_commands.json':
        filepath = os.path.join(input_folder, filename)
        
        with open(filepath, 'r') as f:
            # Load the data from one JSON file (which is a list of commands)
            data = json.load(f)
            # Add all items from that list to our main list
            combined_data.extend(data)
            print(f"  -> Merged {filename} ({len(data)} entries)")

# Write the complete list to the new output file
with open(output_file, 'w') as f:
    json.dump(combined_data, f, indent=4)

print(f"\n✅ Success! All files have been combined into {output_file}")
print(f"Total entries: {len(combined_data)}")