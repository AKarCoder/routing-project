from flask import Flask, request, jsonify
from flask_cors import CORS

import osmnx as ox  # pyright: ignore[reportMissingImports]
from engine import *

app = Flask(__name__)

CORS(app)

# Load map when server starts
print("---Initializing Backend Engine---")
G = load_map()

# Build an adjacency list (using dict) from G
adj_list = make_adjacency_list(G)

print(f"Adjacency List successfully created with {len(adj_list)} nodes!")


# make a endpoint on your server
@app.route("/path", methods=["POST"])
def handleRouting():
    # Extract JSON payload
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    # Get hold of the payload like dict

    src_latlng = data.get("src", None)
    dest_latlng = data.get("dest", None)

    print(
        f"The source is at lat : {src_latlng.get('lat')} and lng : {src_latlng.get('lng')}"
    )
    print(
        f"The destination is at lat : {dest_latlng.get('lat')} and lng : {dest_latlng.get('lng')}"
    )

    # Now, we have the lat lng pairs:
    shortest_distance, shortest_path_coordinates = path_finder(
        G, adj_list, src_latlng, dest_latlng
    )

    # print(f"Shortest Distance : {shortest_distance}")
    # print(f"Shortest Path : {shortest_path_coordinates}")

    return jsonify(
        {
            "status": "success",
            "shortestDistance": shortest_distance,
            "shortestPath": shortest_path_coordinates,
        }
    )


# Run the Flask App

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
