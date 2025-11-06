import networkx as nx
import pandas as pd
from typing import Dict, Tuple

# --- 1. Graph Model Construction ---
# Define the capacity data for the network edges
capacities_data = {
    ('Термінал 1', 'Склад 1'): 25,
    ('Термінал 1', 'Склад 2'): 20,
    ('Термінал 1', 'Склад 3'): 15,
    ('Термінал 2', 'Склад 3'): 15,
    ('Термінал 2', 'Склад 4'): 30,
    ('Термінал 2', 'Склад 2'): 10,
    ('Склад 1', 'Магазин 1'): 15,
    ('Склад 1', 'Магазин 2'): 10,
    ('Склад 1', 'Магазин 3'): 20,
    ('Склад 2', 'Магазин 4'): 15,
    ('Склад 2', 'Магазин 5'): 10,
    ('Склад 2', 'Магазин 6'): 25,
    ('Склад 3', 'Магазин 7'): 20,
    ('Склад 3', 'Магазин 8'): 15,
    ('Склад 3', 'Магазин 9'): 10,
    ('Склад 4', 'Магазин 10'): 20,
    ('Склад 4', 'Магазин 11'): 10,
    ('Склад 4', 'Магазин 12'): 15,
    ('Склад 4', 'Магазин 13'): 5,
    ('Склад 4', 'Магазин 14'): 10
}

# Create a directed graph
G = nx.DiGraph()

# Add edges with their respective capacities
for (u, v), cap in capacities_data.items():
    G.add_edge(u, v, capacity=cap)

# Define auxiliary nodes: Source and Sink
SOURCE = 'Source'
SINK = 'Sink'
LARGE_CAP = 999999  # Large capacity for auxiliary edges to not limit the max flow

# Connect Source to Terminals
terminals = ['Термінал 1', 'Термінал 2']
for t in terminals:
    G.add_edge(SOURCE, t, capacity=LARGE_CAP)

# Connect Stores to Sink
# Get the list of all store nodes
all_nodes = list(G.nodes)
stores = sorted([n for n in all_nodes if n.startswith('Магазин')], key=lambda x: int(x.split()[-1]))
for s in stores:
    G.add_edge(s, SINK, capacity=LARGE_CAP)

# --- 2. Apply Edmonds-Karp Algorithm ---
# Compute the maximum flow and the flow distribution
max_flow_value, flow_dict = nx.maximum_flow(
    G, SOURCE, SINK, flow_func=nx.algorithms.flow.edmonds_karp
)

# --- 3. Flow Analysis and Report Generation ---

def calculate_terminal_store_flow(flow_dict: Dict, terminals: list, stores: list) -> Dict[Tuple[str, str], float]:
    """
    Calculates the proportion of the flow from each Terminal to each Store.
    This is necessary because some warehouses (Склад 2, Склад 3) are multi-sourced.
    The flow to a store is proportionally distributed based on the terminal's 
    inflow contribution to the intermediate warehouse.
    """
    terminal_store_flow = {}
    
    for term in terminals:
        # Initialize all (Terminal, Store) pairs to 0 flow
        for store in stores:
            terminal_store_flow[(term, store)] = 0.0

    # Calculate the flow from each warehouse (Склад) to each store
    for u, flows_out in flow_dict.items():
        if u.startswith('Склад'):
            # Calculate the total inflow to the current warehouse 'u' from Terminals
            inflow_contributions = {}
            total_inflow = 0.0
            
            for term in terminals:
                inflow = flow_dict.get(term, {}).get(u, 0.0)
                inflow_contributions[term] = inflow
                total_inflow += inflow

            # Distribute the flow from the warehouse 'u' to the stores
            for store, flow_to_store in flows_out.items():
                if store.startswith('Магазин') and flow_to_store > 0 and total_inflow > 0:
                    for term, inflow in inflow_contributions.items():
                        # Calculate the proportional share
                        t_share = (inflow / total_inflow) * flow_to_store
                        terminal_store_flow[(term, store)] += t_share
                        
    return terminal_store_flow

terminal_store_flow = calculate_terminal_store_flow(flow_dict, terminals, stores)

# Prepare the final report table data
full_report_rows = []
for term in terminals:
    for store in stores:
        actual_flow = terminal_store_flow.get((term, store), 0.0)
        full_report_rows.append((term, store, round(actual_flow, 2)))

# --- Display Results ---
print(f"Max Flow Value in the Network: {max_flow_value} units.")
print("\n--- Detailed Flow Distribution (Terminal to Store) Report ---")

# Convert to DataFrame for clean presentation
df_report = pd.DataFrame(full_report_rows, columns=["Terminal", "Store", "Actual Flow (units)"])
print(df_report.to_markdown(index=False))

print("\n--- Analysis of Edge Flows (Non-zero flows only) ---")
print("{:<15} {:<15} {:<10} {:<10}".format("From Node", "To Node", "Flow", "Capacity"))
print("-" * 50)
for u, flows in flow_dict.items():
    for v, flow in flows.items():
        if flow > 0 and u not in [SOURCE] and v not in [SINK]:
            capacity = G[u][v].get('capacity', 'N/A')
            print("{:<15} {:<15} {:<10} {:<10}".format(u, v, flow, capacity))
print("-" * 50)