import requests
import pandas as pd

class RiotClient:
    def __init__(self, api_key, region="americas"):
        self.api_key = api_key
        self.region = region
        self.base_url = f"https://{region}.api.riotgames.com"

    def get_puuid_by_ign(self, game_name, tag_line):
        """
        Parameters:
            game_name: Elucidaze
            tag_line: #NA1

        Returns:
            puuid
        """
        url = f"{self.base_url}/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        headers = {"X-Riot-Token": self.api_key}

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()['puuid']

    def get_match_ids_by_puuid(self, puuid, start=0, count=20):
        """
        GET /lol/match/v5/matches/by-puuid/{puuid}/ids
        Optional query params:
          start: index of the first match (default 0)
          count: number of match IDs to return (default 20, max 100)
        """
        url = f"{self.base_url}/lol/match/v5/matches/by-puuid/{puuid}/ids"
        headers = {"X-Riot-Token": self.api_key}
        params = {
            "start": start,
            "count": count
        }

        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()

    def get_match_record_by_match_id(self, match_id):
        """
        GET /lol/match/v5/matches/{matchId}
        Returns a DataFrame with 10 champions, win/loss, and game type.
        """
        url = f"{self.base_url}/lol/match/v5/matches/{match_id}"
        headers = {"X-Riot-Token": self.api_key}

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        info = data.get("info", {})
        game_mode = info.get('gameMode')
        if game_mode != "ARAM":
            print("Not ARAM. No data collected")
            return pd.DataFrame()
        
        participants = info.get("participants", [])
        champions = [p["championName"] for p in participants]
        riot_id_game_name = [p["riotIdGameName"] for p in participants]
        riot_id_tagline = [p["riotIdTagline"] for p in participants]
        team1_win = participants[0]["win"] #Check the first champion for win/loss. This is the team1 win loss
        win = 1 if team1_win else 0

        # # Build DataFrame
        row_data = {}
        row_data["win_loss"] = win
        row_data["match_id"] = match_id
        for i, champ in enumerate(champions):
            row_data[f"p{i+1}_champion"] = champ
        for i, (game_name, tagline) in enumerate(zip(riot_id_game_name, riot_id_tagline)):
            row_data[f"p{i+1}_game_name"] = game_name
            row_data[f"p{i+1}_tagline"] = tagline

        df = pd.DataFrame([row_data])
        return df


# dfs = []
# for match_id in match_ids:
#     df = api.get_match_by_match_id(match_id)
#     if df is not None:  # skip non-ARAM matches
#         dfs.append(df)

# combined_df = pd.concat(dfs, ignore_index=True)