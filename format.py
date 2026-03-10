def clean_answers_file(file_path):
    unique_entries = {}

    with open(file_path, "r") as file:
        for line in file:
            line = line.strip()
            if line:
                # Process each block of data
                parts = line.split("|")
                if len(parts) >= 2:
                    image_id = parts[0]  # Image URL
                    character_name = parts[1]  # Character name
                    unique_entries[image_id] = character_name  # Avoid duplicates

    # Write the cleaned and simplified format back to the file
    with open(file_path, "w") as file:
        for image_id, character_name in unique_entries.items():
            file.write(f"{image_id}|{character_name}\n")

    print(f"File cleaned and simplified. Total unique entries: {len(unique_entries)}")

# Run the cleaner
if __name__ == "__main__":
    clean_answers_file("chiaki_answers.txt")
