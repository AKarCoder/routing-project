import osmnx as ox  # pyright: ignore[reportMissingImports]
import time
import os
import heapq


def load_map():

    filepath = "parkstreet_drive.graphml"

    if os.path.exists(filepath):

        print(f"---Loading {filepath} from disk---")
        G = ox.load_graphml(filepath)

    else:
        print("---Downloading Park Street Area---")

        center_point = (22.5488, 88.3522)

        # 1500 m radius from center_point
        G = ox.graph_from_point(center_point, dist=1500, network_type="drive")

        ox.save_graphml(G, filepath)

        print("Download Complete")

    return G


def make_adjacency_list(G):
    """
    Turns a OSMnx graph into an adjacency list of nodeId with corresponding list of tuple (neighbour, length)
    """
    adj_list = {}

    for u, v, data in G.edges(data=True):

        if u not in adj_list:
            # the node u isn't present
            adj_list[u] = []

        # Get the length data from edge's dict
        weight = data.get("length", 0.0)

        adj_list[u].append((v, weight))

    return adj_list


def djikstra(adj_list, startNode, endNode):

    # Start the heap with startNode who's distance from source(startNode) is 0.0
    pq = [(0.0, startNode)]

    # route is a dict mapping a node to another node (a node to the node from which it's shortest)
    route = {startNode: -1}

    # Dict to keep track of the shortest known distance to that Node
    distances = {startNode: 0.0}

    while pq:
        curr_distance, curr_node = heapq.heappop(pq)

        # Already on the endNode (destination), no point looking further
        if curr_node == endNode:
            return curr_distance, route

        # Get the shortest distance to curr_node currently showing in disatnces dict (infinity if not found)
        curr_shortest_distance = distances.get(curr_node, float("inf"))

        # Skip this current node -> it's curr_distance is greater than what's showing in distances
        if curr_distance > curr_shortest_distance:
            continue

        # Looping through the neighbours of u(curr_node)
        for v, distance_from_u in adj_list.get(curr_node, []):

            # If we find a new route < existing (current shortest in distances) -> update the distances dict (relaxation)
            if (curr_distance + distance_from_u) < distances.get(v, float("inf")):

                # Update the distances and route dicts:
                route[v] = curr_node

                distances[v] = curr_distance + distance_from_u

                # Update the heap with the current shortest distance to node v
                heapq.heappush(pq, (curr_distance + distance_from_u, v))

    return float("inf"), route  # Return inf if endNode not reachable


def get_test_nodes(adj_list):
    """Get a few test nodes"""
    for source, neighbours in adj_list.items():

        if len(neighbours) >= 3:
            print("--- TEST DATA FOUND ---")
            print(f"Start Node ID (Source): {source}")
            print(
                "\nDirectly Connected Neighbors (Target Node ID, Distance in meters):"
            )

            for neighbour_id, distance in neighbours:
                print(f" -> Target Node Id : {neighbour_id} | {distance:.2f} meters")

                # Get some sub neighbours
                sub_neighbours = adj_list.get(neighbour_id, [])

                if sub_neighbours:
                    next_hop_id, next_hop_distance = sub_neighbours[0]

                    print(
                        f"     └─ Next Hop from this neighbor: {next_hop_id} | Distance: {next_hop_distance:.2f} meters"
                    )

            print("-----------------------")
            break


def shortest_route(route, startNode, endNode):

    curr_node = endNode

    shortest_path = [endNode]

    while curr_node != startNode:

        nearest_node = route.get(curr_node)

        shortest_path.append(nearest_node)

        # Update the curr_node
        curr_node = nearest_node

    return shortest_path


def snapping_to_nodes(G, src, dest):

    src_node_id = ox.nearest_nodes(G, X=src.get("lng"), Y=src.get("lat"))
    dest_node_id = ox.nearest_nodes(G, X=dest.get("lng"), Y=dest.get("lat"))

    return src_node_id, dest_node_id


def path_finder(G, adj_list, src, dest):

    src_node_id, dest_node_id = snapping_to_nodes(G, src, dest)

    shortest_distance, route = djikstra(adj_list, src_node_id, dest_node_id)

    shortest_path = shortest_route(route, src_node_id, dest_node_id)

    # Shortest Path is a list of node ids
    # Shortest distance is a numeric value in meters
    shortest_path_coord = [
        (G.nodes[node]["y"], G.nodes[node]["x"]) for node in shortest_path
    ]

    return shortest_distance, shortest_path_coord


# When run directly
if __name__ == "__main__":
    G = load_map()
    print(f"Nodes: {len(G.nodes())}")
