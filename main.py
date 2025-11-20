from riot_client import RiotClient
from crawler import Crawler
import pandas as pd
import datetime
import time
import os

def main():
    api_key = "{your api key here}"
    client = RiotClient(api_key)
    crawler = Crawler(client)

    
    folder = "datasets"
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dataset_path = os.path.join(folder, f"dataset_{timestamp}.csv")

    while True:

        crawler.crawl("fraszledazzle", "NA1", dataset_path)
        time.sleep(2)



if __name__ == "__main__":
    main()
