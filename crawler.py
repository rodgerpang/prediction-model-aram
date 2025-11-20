import os
import csv
import datetime
import random
import pandas as pd
from riot_client import RiotClient

class Crawler:
    def __init__(self, riot_client):
        self.riot_client = riot_client
        print("Initialized match crawler!")



    
    def crawl(self, game_name, tagline, dataset_path):
        if not os.path.exists(dataset_path):
            df = self.get_random_aram_match_by_ign(game_name, tagline, dataset_path)
            df.to_csv(dataset_path, index=False)
            print("Wrote first line.")
        else:
            read_df = pd.read_csv(dataset_path)
            last_rows = read_df.tail(10) # Check the last 10 rows in the dataset
            players = [] # list of tuples
            # Collect the last 10 players
            for i in range(1, 11):
                name_col = f"p{i}_game_name"
                tag_col = f"p{i}_tagline"
                if name_col in last_rows.columns and tag_col in last_rows.columns:
                    for idx, row in last_rows.iterrows():
                        players.append((row[name_col], row[tag_col]))
            # Select a random player
            random_player = random.choice(players)
            random_game_name, random_tagline = random_player

            # Get a random match from that player
            df = self.get_random_aram_match_by_ign(random_game_name, random_tagline, dataset_path)

            # Skip append if empty
            if df.empty:
                print("Skipping append - no valid ARAM match found")
                return

            # Append new line
            df.to_csv(dataset_path, mode='a', index=False, header=False)
            print(f"Success")
    

        
    def get_random_aram_match_by_ign(self, game_name, tagline, dataset_path):
        puuid = self.riot_client.get_puuid_by_ign(game_name, tagline)
        matches = self.riot_client.get_match_ids_by_puuid(puuid)
        match_id = random.choice(matches)

        # Collect existing match ids
        existing_match_ids = set()
        if os.path.exists(dataset_path):
            existing_match_ids = set(pd.read_csv(dataset_path)["match_id"].astype(str))

        # Return empty dataframe if match id exists
        if match_id in existing_match_ids:
            print(f"Match {match_id} already exists. Skipping append")
            return pd.DataFrame()
        
        # Attempt to append match
        df = self.riot_client.get_match_record_by_match_id(match_id)
        if not df.empty:
            return df
        else:
            print(f"Checked {game_name}#{tagline}. Random match was not ARAM.")
            return pd.DataFrame()
            