import json
import os
import argparse
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

def load_data(timelines_path="output/persona_timelines.json", conversations_path="output/conversations.json"):
    """
    Mock loading of the server-stored conversation datasets.
    You will need to point this to your actual JSON paths.
    """
    if not os.path.exists(timelines_path) or not os.path.exists(conversations_path):
        print("Warning: Actual server files not found locally. Proceeding with mock parsing logic...")
        # If files don't exist, we will return some dummy payload representing the server data
        return generate_mock_data()
        
    with open(timelines_path, "r") as f:
        timelines = json.load(f)
    with open(conversations_path, "r") as f:
        conversations = json.load(f)
        
    return timelines, conversations

def generate_mock_data():
    """Generates server-like mock data so the script doesn't crash locally."""
    timelines = {
        "P_001": {
            "life_events": [
                {"year": 2017, "event_type": "marriage", "description": "Got married"},
                {"year": 2021, "event_type": "major_accident", "description": "Had major accident"},
                {"year": 2023, "event_type": "job_promotion", "description": "Got job promotion / salary increase"}
            ]
        }
    }
    
    # We simulate reading latent stats at the end of each year's interaction
    conversations = {
        "P_001": [
            {"year": 2015, "end_state": {"commitment": 0.3, "trust_level": 0.4, "price_sensitivity": 0.8}},
            {"year": 2016, "end_state": {"commitment": 0.4, "trust_level": 0.5, "price_sensitivity": 0.75}},
            {"year": 2017, "end_state": {"commitment": 0.6, "trust_level": 0.6, "price_sensitivity": 0.7}},  # Marriage
            {"year": 2018, "end_state": {"commitment": 0.65, "trust_level": 0.65, "price_sensitivity": 0.7}},
            {"year": 2019, "end_state": {"commitment": 0.7, "trust_level": 0.7, "price_sensitivity": 0.65}},
            {"year": 2020, "end_state": {"commitment": 0.72, "trust_level": 0.75, "price_sensitivity": 0.6}},
            {"year": 2021, "end_state": {"commitment": 0.9, "trust_level": 0.85, "price_sensitivity": 0.2}}, # Major Accident -> low price sensitivity, high commitment to safety
            {"year": 2022, "end_state": {"commitment": 0.85, "trust_level": 0.8, "price_sensitivity": 0.3}},
            {"year": 2023, "end_state": {"commitment": 0.9, "trust_level": 0.85, "price_sensitivity": 0.1}}, # Job promotion -> budget improved
            {"year": 2024, "end_state": {"commitment": 0.95, "trust_level": 0.9, "price_sensitivity": 0.1}},
            {"year": 2025, "end_state": {"commitment": 0.95, "trust_level": 0.95, "price_sensitivity": 0.05}},
        ]
    }
    return timelines, conversations


def plot_persona_timeline(persona_id, timelines, conversations, output_file="life_events_plot.png"):
    """
    Parses the trajectory of latent states over years and overlays Life Events.
    """
    if persona_id not in timelines or persona_id not in conversations:
        print(f"Error: Persona {persona_id} not found in the dataset.")
        return

    events = timelines[persona_id].get("life_events", [])
    convo_history = conversations[persona_id]
    
    years = []
    commitment_scores = []
    trust_scores = []
    price_scores = []
    
    # Sort history chronologically
    convo_history = sorted(convo_history, key=lambda x: x["year"])
    
    for entry in convo_history:
        years.append(entry["year"])
        state = entry.get("end_state", {})
        
        commitment_scores.append(state.get("commitment", 0.0))
        trust_scores.append(state.get("trust_level", 0.0))
        price_scores.append(state.get("price_sensitivity", 0.0))

    # --- Plotting ---
    plt.figure(figsize=(12, 6))
    
    plt.plot(years, commitment_scores, label="Commitment", marker='o', linewidth=2.5, color="#1f77b4")
    plt.plot(years, trust_scores, label="Trust Level", marker='s', linewidth=2.5, color="#2ca02c")
    plt.plot(years, price_scores, label="Price Sensitivity", marker='^', linewidth=2.5, color="#d62728", linestyle="--")

    # Overlay Life Events as vertical dashed lines
    colors = ['#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    for idx, event in enumerate(events):
        ev_year = event["year"]
        ev_desc = event["description"]
        ev_type = event["event_type"]
        
        c = colors[idx % len(colors)]
        plt.axvline(x=ev_year, color=c, linestyle=':', alpha=0.8, linewidth=2)
        
        # Add a text annotation for the event
        plt.text(ev_year + 0.1, 0.05 + (0.1 * idx), f"Event: {ev_desc}", 
                 rotation=90, color=c, fontsize=10, fontweight='bold',
                 bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', pad=1))

    plt.title(f"Latent Persuasion State Evolution for {persona_id}", fontsize=16, pad=20)
    plt.xlabel("Year", fontsize=12)
    plt.ylabel("Score Normalized (0.0 to 1.0)", fontsize=12)
    
    # Adjust ticks to be integers
    plt.xticks(years)
    plt.ylim(0, 1.1)
    
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc="upper left")
    plt.tight_layout()
    
    plt.savefig(output_file, dpi=300)
    print(f"Plot successfully saved to {output_file}")
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plot Persona Life Events against Latent Variables.")
    parser.add_argument("--persona", type=str, default="P_001", help="Target Persona ID to plot.")
    parser.add_argument("--timelines", type=str, default="output/persona_timelines.json", help="Path to timelines json.")
    parser.add_argument("--conversations", type=str, default="output/conversations.json", help="Path to conversations json.")
    
    args = parser.parse_args()
    
    print("Loading data...")
    timelines, conversations = load_data(args.timelines, args.conversations)
    
    plot_persona_timeline(args.persona, timelines, conversations)
