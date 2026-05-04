def read_json_file(file_path):
    import json
    with open(file_path, 'r') as file:
        return json.load(file)

def write_json_file(file_path, data):
    import json
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

def append_to_json_file(file_path, new_data):
    import json
    data = read_json_file(file_path)
    data.append(new_data)
    write_json_file(file_path, data)

def clear_json_file(file_path):
    import json
    with open(file_path, 'w') as file:
        json.dump([], file)

# Additional utility functions can be added as needed.