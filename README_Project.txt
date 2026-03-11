1. Overview
    This project implements an interactive command-line application called Game Developer Network Analysis Application

2. How to run & interact
    First, run demo.py.
    When the program runs, users see a main menu with five options:

    1 – Search developer & show collaboration network
    2 – Find shortest path between two developers
    3 – Show most connected developers
    4 – Get game recommendations by developer
    5 – Exit
    Users can enter the number corresponding to their choice and follow prompts for further input.

    Feature 1: Search developer & show collaboration network
        Users enter a developer name.
        The program displays:
            - Developer info (name, number of games, average rating)
            - Recent games
            - Direct collaborators (depth=1)
            - Collaboration network stats (depth=2)
    
    Feature 2: Find shortest path between two developers
        Users enter two developer names.
        The program displays:
            - The shortest collaboration path between them.
    
    Feature 3: Show most connected developers
        No user input needed.
        The program displays:
            - A ranked list of developers by number of direct collaborators.
    
    Feature 4: Get game recommendations by developer
        Users enter a developer name.
        The program displays:
            - A list of recommended games based on genre overlap and ratings.

3. Network structure
    Nodes: Each node represents a developer.
    Node attributes:
        - name
        - num_games
        - games
        - num_collaborators
        - collaborators
        - genres
        - avg_rating

    Edges: Each edge represents a collaboration between two developers.
        - Edges are recorded in both directions.
