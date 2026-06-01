    import os
import sys
import requests
import urllib.parse

def encode_file_path(file_path):
    # Split the file path into parts
    parts = file_path.split('/')

    # URL-encode each part to handle spaces and other special characters
    encoded_parts = [urllib.parse.quote(part) for part in parts]

    # Rejoin the parts into a complete file URI
    encoded_file_uri =  '/'.join(encoded_parts)

    return encoded_file_uri

def load_rdf_to_blazegraph(file_path):
    # Blazegraph update endpoint
    update_endpoint = "http://localhost:9999/blazegraph/namespace/kb/sparql"

    # SPARQL update statement to load data
    load_query = f"LOAD <{file_path}>"

    # URL-encoded update query
    params = {"update": load_query}

    # Send the POST request
    response = requests.post(update_endpoint, params=params)

    # Check the response
    if response.ok:
        print(f"Data loading successful for {file_path}")
    else:
        print(f"Data loading failed for {file_path} with status code {response.status_code}: {response.text}")

def drop_all_data():
    # Blazegraph update endpoint
    update_endpoint = "http://localhost:9999/blazegraph/namespace/kb/sparql"

    # SPARQL update statement to drop all data
    update_query = "DROP ALL"

    # URL-encoded update query
    params = {"update": update_query}

    # Send the POST request
    response = requests.post(update_endpoint, params=params)

    # Check the response
    if response.ok:
        print("All data successfully dropped from the store.")
    else:
        print(f"Failed to drop data with status code {response.status_code}: {response.text}")


def main():
    # Check if the path is provided as a command-line argument
    if len(sys.argv) == 1:
        drop_all_data()
        return
    elif len(sys.argv) < 2:
        sys.exit(1)
    
    # Path to RDF file or directory
    rdf_path = sys.argv[1]

    # Check if the path is a file or a directory
    if os.path.isdir(rdf_path):
        # If directory, load all RDF files
        for filename in os.listdir(rdf_path):
            if filename.endswith(".rdf"):
                file_path = os.path.join(rdf_path, filename)
                rdf_file=encode_file_path(file_path)
                file_uri = f"file:///{rdf_file}"
                load_rdf_to_blazegraph(file_uri)

    elif os.path.isfile(rdf_path) and rdf_path.endswith('.rdf'):
        rdf_path=encode_file_path(rdf_path)
        # If single RDF file, load it
        file_uri = f"file:///{rdf_path}"
        load_rdf_to_blazegraph(file_uri)
    else:
        print("Provided path is neither an RDF file nor a directory")

if __name__ == "__main__":
    main()

