
import sys
import os
import json
import ast
import pandas as pd
from collections import defaultdict, deque
from typing import List, Set, Dict, Tuple, Optional


class GameDeveloperNetwork:
    """Builds and analyzes game developer collaboration networks."""
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize network from game dataframe.
        
        Args:
            df: DataFrame with 'Team' (developers) and 'Genres' columns
        """
        self.df = df
        self.developers: Set[str] = set()
        self.developer_games: Dict[str, List[Dict]] = defaultdict(list)
        self.developer_genres: Dict[str, Set[str]] = defaultdict(set)
        self.edges: Dict[str, Set[str]] = defaultdict(set)
        
        self._build_network()
    
    def _build_network(self) -> None:
        """Build the developer collaboration network."""
        cols = set(self.df.columns)
        
        for idx, row in self.df.iterrows():
            team_raw = row.get('Team', None)
            genres_raw = row.get('Genres', None)

            if pd.isna(team_raw) or pd.isna(genres_raw):
                continue
            
            # Parse team
            if isinstance(team_raw, str):
                try:
                    team = ast.literal_eval(team_raw)
                except Exception:
                    team = [team_raw]
            elif isinstance(team_raw, (list, tuple, set)):
                team = list(team_raw)
            else:
                team = [team_raw]
            
            # Normalize to clean string list
            team = [str(t).strip() for t in team if str(t).strip()]
            if not team:
                continue
            
            # Parse genres
            if isinstance(genres_raw, str):
                try:
                    genres_list = ast.literal_eval(genres_raw)
                    if not isinstance(genres_list, (list, tuple, set)):
                        genres_list = [genres_list]
                except Exception:
                    genres_list = [g.strip() for g in genres_raw.split(',') if g.strip()]
            elif isinstance(genres_raw, (list, tuple, set)):
                genres_list = list(genres_raw)
            else:
                genres_list = []

            genres = [str(g).strip() for g in genres_list if str(g).strip()]
            
            rating_val = 0.0
            rating_cols = ['rating', 'Rating', 'score', 'Score']
            for c in rating_cols:
                if c in cols:
                    rating_val = row.get(c, 0.0)
                    break
            
            try:
                rating_val = float(rating_val) if pd.notna(rating_val) else 0.0
            except Exception:
                rating_val = 0.0
            

            if 'Title' in cols:
                title_val = row.get('Title', 'Unknown')
            else:
                title_val = 'Unknown'
            title_val = str(title_val) if not pd.isna(title_val) else 'Unknown'
            
            website_val = row.get('website', '')
            if pd.isna(website_val):
                website_val = ''
            for dev in team:
                self.developers.add(dev)
                
                self.developer_games[dev].append({
                    'title': title_val,
                    'genres': genres,
                    'rating': rating_val,
                    'website': website_val,
                })
                self.developer_genres[dev].update(genres)
            
            for i, dev1 in enumerate(team):
                for dev2 in team[i+1:]:
                    if dev1 == dev2:
                        continue
                    self.edges[dev1].add(dev2)
                    self.edges[dev2].add(dev1)
        
        print(f"Network has been built. {len(self.developers)} developers, {len(self.edges)} nodes with connections")
    
    def get_developer_info(self, developer: str) -> Optional[Dict]:
        """Get detailed information about a developer."""
        if developer not in self.developers:
            return None
        
        games = self.developer_games.get(developer, [])
        collaborators = self.edges.get(developer, set())
        genres = self.developer_genres.get(developer, set())
        
        avg_rating = 0.0
        if games:
            ratings = [g.get('rating', 0.0) or 0.0 for g in games]
            try:
                avg_rating = sum(ratings) / len(ratings)
            except ZeroDivisionError:
                avg_rating = 0.0
        
        return {
            'name': developer,
            'num_games': len(games),
            'games': games,
            'num_collaborators': len(collaborators),
            'collaborators': sorted(collaborators),
            'genres': sorted(genres),
            'avg_rating': avg_rating,
        }
    
    def get_collaboration_network(self, developer: str, depth: int = 2) -> Dict:
        """
        Get developer's collaboration network (BFS to specified depth).
        
        Args:
            developer: Developer name to search for
            depth: How many layers of collaborators to include
        
        Returns:
            Dict with nodes and edges of the network
        """
        if developer not in self.developers:
            return {'error': 'Developer not found'}
        
        visited: Set[str] = set()
        nodes: Dict[str, Dict] = {}
        edges_list: List[Tuple[str, str]] = []
        queue = deque([(developer, 0)])
        
        while queue:
            current_dev, current_depth = queue.popleft()
            
            if current_dev in visited or current_depth > depth:
                continue
            
            visited.add(current_dev)
            info = self.get_developer_info(current_dev)
            if info:
                nodes[current_dev] = {
                    'games': info['num_games'],
                    'rating': round(info['avg_rating'], 2),
                    'depth': current_depth,
                }
            
            # Add collaborators to queue
            for collab in self.edges.get(current_dev, []):
                if current_depth < depth:
                    if current_dev < collab:
                        edge: Tuple[str, str] = (current_dev, collab)
                    else:
                        edge: Tuple[str, str] = (collab, current_dev)
                    if edge not in edges_list:
                        edges_list.append(edge)
                if collab not in visited and current_depth < depth:
                    queue.append((collab, current_depth + 1))
        
        return {
            'nodes': nodes,
            'edges': edges_list,
            'center': developer,
        }
    
    def shortest_path(self, dev1: str, dev2: str) -> Optional[List[str]]:
        """
        Find shortest connection path between two developers using BFS.
        
        Args:
            dev1: Starting developer
            dev2: Target developer
        
        Returns:
            List of developers representing the shortest path, or None if no path exists
        """
        if dev1 not in self.developers or dev2 not in self.developers:
            return None
        
        if dev1 == dev2:
            return [dev1]
        
        visited = {dev1}
        queue = deque([(dev1, [dev1])])
        
        while queue:
            current, path = queue.popleft()
            
            for neighbor in self.edges.get(current, []):
                if neighbor == dev2:
                    return path + [dev2]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None
    
    def get_most_connected(self, top_n: int = 10) -> List[Tuple[str, int]]:
        """Get the most connected developers (hub nodes)."""
        connections = [(dev, len(self.edges.get(dev, set()))) for dev in self.developers]
        connections.sort(key=lambda x: x[1], reverse=True)
        return connections[:top_n]
    
    def get_recommendations(self, developer: str, top_n: int = 5) -> List[Dict]:
        """
        Get game recommendations based on developer's style.
        
        Analyzes genres and collaborators to recommend similar games.
        
        Args:
            developer: Developer to base recommendations on
            top_n: Number of recommendations to return
        
        Returns:
            List of recommended games with reasoning
        """
        if developer not in self.developers:
            return []
        
        info = self.get_developer_info(developer)
        if not info:
            return []
        
        target_genres = set(info['genres'])
        if not target_genres:
            return []
        
        # Score other games by genre match
        scored_games: List[Dict] = []
        
        for other_dev in self.developers:
            if other_dev == developer:
                continue
            
            other_info = self.get_developer_info(other_dev)
            if not other_info:
                continue
            
            other_genres = set(other_info['genres'])
            genre_overlap = len(target_genres & other_genres)
            
            if genre_overlap > 0:
                for game in other_info['games']:
                    game_genres_raw = game.get('genres', [])
                    if isinstance(game_genres_raw, (list, tuple, set)):
                        game_genres = set(game_genres_raw)
                    else:
                        game_genres = {str(game_genres_raw)}
                    
                    genre_match = len(game_genres & target_genres)
                    if genre_match > 0:
                        rating = game.get('rating', 0.0) or 0.0
                        try:
                            rating = float(rating)
                        except Exception:
                            rating = 0.0
                        
                        score = (genre_match * 10) + other_info['avg_rating']
                        scored_games.append({
                            'title': game.get('title', 'Unknown'),
                            'developer': other_dev,
                            'genres': sorted(game_genres),
                            'rating': rating,
                            'match_score': round(score, 2),
                            'reason': f"Genre match ({genre_overlap} shared genres)",
                        })
        
        # Sort by score and return top N
        scored_games.sort(key=lambda x: x['match_score'], reverse=True)
        
        seen = set()
        unique_recs = []
        for rec in scored_games:
            key = (rec['title'], rec['developer'])
            if key in seen:
                continue
            seen.add(key)
            unique_recs.append(rec)
            if len(unique_recs) >= top_n:
                break
        
        return unique_recs


def display_menu() -> str:
    """Display main menu and get user choice."""
    print(f"\n{'='*70}")
    print("GAME DEVELOPER NETWORK ANALYSIS - MAIN MENU")
    print(f"{'='*70}")
    print("  1 - Search developer & show collaboration network")
    print("  2 - Find shortest path between two developers")
    print("  3 - Show most connected developers")
    print("  4 - Get game recommendations by developer")
    print("  5 - Exit")
    print(f"{'='*70}")
    return input("Select an option (1-5): ").strip()


def search_developer_network(network: GameDeveloperNetwork) -> None:
    """Feature 1: Search developer and display collaboration network."""
    print(f"\n{'='*70}")
    print("SEARCH DEVELOPER & COLLABORATION NETWORK")
    print(f"{'='*70}")
    
    developer = input("Enter developer name: ").strip()
    
    info = network.get_developer_info(developer)
    if not info:
        print(f"Developer '{developer}' not found.")
        return
    
    print(f"\n{'─'*70}")
    print(f"Developer: {info['name']}")
    print(f"{'─'*70}")
    print(f"Games Published: {info['num_games']}")
    print(f"Average Rating: {info['avg_rating']:.2f}")
    print(f"Primary Genres: {', '.join(info['genres'][:5]) if info['genres'] else 'N/A'}")
    
    # Show recent games
    print(f"\nRecent Games ({min(5, len(info['games']))} shown):")
    for i, game in enumerate(info['games'][:5], 1):
        rating = game.get('rating', 0.0) or 0.0
        try:
            rating = float(rating)
        except Exception:
            rating = 0.0
        title_display = game.get('title', 'Unknown')
        website = game.get('website', '')
        if website and str(website).strip().lower() not in ['nan', '']:
            title_display = f"{title_display} ({website})"

        print(f"  {i}. {title_display} - Rating: {rating:.1f}")
    
    # Show collaborators
    print(f"\nDirect Collaborators (depth=1) ({info['num_collaborators']}): ")
    collab_list = info['collaborators'][:10]
    for i, collab in enumerate(collab_list, 1):
        collab_info = network.get_developer_info(collab)
        if collab_info:
            print(f"  {i}. {collab} ({collab_info['num_games']} games, "
                  f"avg rating: {collab_info['avg_rating']:.2f})")
        else:
            print(f"  {i}. {collab}")
    
    if len(collab_list) < len(info['collaborators']):
        print(f"  ... and {len(info['collaborators']) - len(collab_list)} more")
    
    # Show expanded network
    print(f"\nCollaboration Network (depth=2)")
    net_info = network.get_collaboration_network(developer, depth=2)
    if 'error' in net_info:
        print(f"Error: {net_info['error']}")
    else:
        print(f"Network nodes: {len(net_info['nodes'])}")
        print(f"Network edges: {len(net_info['edges'])}")
        print(f"Central hub: {net_info['center']}")


def shortest_path_search(network: GameDeveloperNetwork) -> None:
    """Feature 2: Find shortest connection path between two developers."""
    print(f"\n{'='*70}")
    print("SHORTEST PATH BETWEEN DEVELOPERS")
    print(f"{'='*70}")
    
    dev1 = input("Enter first developer name: ").strip()
    dev2 = input("Enter second developer name: ").strip()
    
    path = network.shortest_path(dev1, dev2)
    
    if path is None:
        print(f"No connection found between '{dev1}' and '{dev2}'.")
        return
    
    print(f"\n{'─'*70}")
    print(f"Shortest Connection Path ({len(path)} steps):")
    print(f"{'─'*70}")
    
    for i, dev in enumerate(path):
        info = network.get_developer_info(dev)
        
        print(f"{dev}")
        if info:
            print(f"({info['num_games']} games, "
                  f"avg rating: {info['avg_rating']:.2f})")
        
        if i < len(path) - 1:
            print(f"↓ collaboration")
    
    print(f"\nPath length: {len(path) - 1} collaboration hops")


def show_most_connected(network: GameDeveloperNetwork) -> None:
    """Feature 3: Show most connected developers."""
    print(f"\n{'='*70}")
    print("MOST CONNECTED GAME DEVELOPERS")
    print(f"{'='*70}")
    
    top_devs = network.get_most_connected(top_n=15)
    
    print(f"\nTop {len(top_devs)} Most Connected Developers:\n")
    print(f"{'Rank':<6} {'Developer':<35} {'Collaborators':<15} {'Games':<8} {'Avg Rating'}")
    print(f"{'-'*70}")
    
    for rank, (dev, collab_count) in enumerate(top_devs, 1):
        info = network.get_developer_info(dev)
        if info:
            print(f"{rank:<6} {dev:<35} {collab_count:<15} {info['num_games']:<8} "
                  f"{info['avg_rating']:.2f}")
    
    print(f"\n{'─'*70}")

def get_recommendations(network: GameDeveloperNetwork) -> None:
    """Feature 4: Get game recommendations based on developer analysis."""
    print(f"\n{'='*70}")
    print("GAME RECOMMENDATIONS BY DEVELOPER ANALYSIS")
    print(f"{'='*70}")
    
    developer = input("Enter developer name to base recommendations on: ").strip()
    
    info = network.get_developer_info(developer)
    if not info:
        print(f"Developer '{developer}' not found.")
        return
    
    recommendations = network.get_recommendations(developer, top_n=10)
    
    if not recommendations:
        print(f"\nNo recommendations found for developer '{developer}'.")
        return
    
    print(f"\n{'─'*70}")
    print(f"Recommendations based on: {developer}")
    print(f"Base genres: {', '.join(info['genres'][:5]) if info['genres'] else 'N/A'}")
    print(f"{'─'*70}\n")
    
    print(f"{'Rank':<6} {'Game Title':<35} {'Developer':<20} {'Match Score':<12} {'Rating'}")
    print(f"{'-'*85}")
    
    for rank, rec in enumerate(recommendations, 1):
        rating = rec.get('rating', 0.0) or 0.0
        try:
            rating = float(rating)
        except Exception:
            rating = 0.0
        title_display = rec.get('title', 'Unknown')
        website = rec.get('website', '')
        if website and str(website).strip().lower() not in ['nan', '']:
            title_display = f"{title_display} ({website})"

        print(f"{rank:<6} {title_display:<45} {rec['developer']:<30} "
        f"{rec['match_score']:<15} {rating:<5.1f}")
    
    print(f"\n{'─'*70}")
    print("(Match Score = 10 × genre overlap + developer's average rating)")


def interactive_demo() -> None:
    """Main interactive demonstration."""
    print("\n" + "=" * 70)
    print("GAME DEVELOPER NETWORK DEMOSTRATION")
    print("=" * 70)
    
    # Get script directory for cache path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cache_file = os.path.join(script_dir, 'cache', 'game_cache.json')
    
    # Load game data
    try:
        with open(cache_file, 'r', encoding='utf-8') as f:
            game_data = json.load(f)
        df = pd.DataFrame(game_data)
    except FileNotFoundError:
        sys.exit(1)
    
    # Build network
    network = GameDeveloperNetwork(df)
    
    while True:
        choice = display_menu()
        
        if choice == '1':
            search_developer_network(network)
        elif choice == '2':
            shortest_path_search(network)
        elif choice == '3':
            show_most_connected(network)
        elif choice == '4':
            get_recommendations(network)
        elif choice == '5':
            print("\nThanks for using. Goodbye!")
            break
        else:
            print("Invalid option. Please select 1-5.")


if __name__ == '__main__':
    interactive_demo()
