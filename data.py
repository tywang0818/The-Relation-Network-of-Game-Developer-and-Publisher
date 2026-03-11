import sys
import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from IPython.display import display

pd.set_option('display.max_colwidth', 50)
pd.set_option('display.width', 1000)


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Load CSV files
    games = pd.read_csv(os.path.join(script_dir, 'games.csv'))
    steam_games = pd.read_csv(os.path.join(script_dir, 'steam.csv'))
    steam_description = pd.read_csv(os.path.join(script_dir, 'steam_description_data.csv'))
    steam_link = pd.read_csv(os.path.join(script_dir, 'steam_support_info.csv'))

    # Rename steam_appid to appid for consistency
    steam_description = steam_description.rename(columns={'steam_appid': 'appid'})
    steam_description = steam_description[['appid', 'detailed_description']]
    steam_link = steam_link.rename(columns={'steam_appid': 'appid'})
    steam_link = steam_link[['appid', 'website']]
    # Merge steam datasets on appid
    steam = steam_games.merge(steam_description, on='appid', how='left')
    steam = steam.merge(steam_link, on='appid', how='left')
    steam = steam.rename(columns={'detailed_description': 'description'})
    games = games.rename(columns={'Rating': 'rating'})
    # Clean website column
    steam['website'] = steam['website'].fillna('').astype(str).str.strip()
    
    def process_df_basic(df: pd.DataFrame) -> pd.DataFrame:
        """Returns a cleaned copy (doesn't modify input)."""
        out = df.copy()
        
        # Strip and normalize string columns
        for c in out.select_dtypes(include=['object']).columns:
            out[c] = out[c].astype(str).str.strip()
        
        # Fill NaN for object columns
        for c in out.select_dtypes(include=['object']).columns:
            out[c] = out[c].replace('nan', '').fillna('')
        
        # Attempt numeric conversion for columns that look numeric
        for c in out.columns:
            if out[c].dtype == object:
                try:
                    out[c] = pd.to_numeric(out[c])
                except Exception:
                    pass
        
        return out
    
    # Apply processing and run simple checks
    games_clean = process_df_basic(games)
    steam_clean = process_df_basic(steam)

    # Select only required columns from steam_clean
    steam_subset = steam_clean[['name', 'website']].copy()

    # Merge website into games_clean
    games_with_web = games_clean.merge(
        steam_subset,
        left_on='Title',
        right_on='name',
        how='left'
    )
    games_with_web = games_with_web.drop(columns=['name'], errors='ignore')

    cache_dir = os.path.join(script_dir, 'cache')
    os.makedirs(cache_dir, exist_ok=True)

    games_json_path = os.path.join(cache_dir, 'game_cache.json')
    steam_json_path = os.path.join(cache_dir, 'steam_cache.json')

    games_with_web.to_json(games_json_path, orient='records', indent=2, force_ascii=False)
    steam_clean.to_json(steam_json_path, orient='records', indent=2, force_ascii=False)

    games_html_path = os.path.join(cache_dir, 'game_cache.html')
    steam_html_path = os.path.join(cache_dir, 'steam_cache.html')
    
    with open(games_html_path, 'w', encoding='utf-8') as f:
        f.write(games_with_web.to_html(index=False))
    with open(steam_html_path, 'w', encoding='utf-8') as f:
        f.write(steam_clean.to_html(index=False))

if __name__ == '__main__':
    main()
