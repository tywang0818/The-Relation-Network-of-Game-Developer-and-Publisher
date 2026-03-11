1. Data Overview
   i. games.csv:
      - General game metadata (Title, developers, Genres, Rating, etc.)
      - Source: https://www.kaggle.com/datasets/arnabchaki/popular-video-games-1980-2023
   ii. steam.csv / steam_description_data.csv / steam_support_info.csv:
      - Steam-specific game data
      - Source: https://www.kaggle.com/datasets/nikdavis/steam-store-games

2. Data Access & Processing
   - Load csv files using pandas.
   - Rename columns for consistency.
   - Subset relevant columns.
   - Normalize fields.
   - Merge datasets.

3. Data Summary
   - id: unique game identifier
   - Title: game title
   - Team: developer(s)
   - rating: user rating score
   - Genres: genre list
   - website: official website URL
   - description: Steam store description
