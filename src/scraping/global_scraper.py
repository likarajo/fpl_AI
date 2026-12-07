# original author : https://github.com/vaastav
# source: https://github.com/vaastav/Fantasy-Premier-League

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from i18n import t
from i18n.cli import bootstrap_language

from parsers import *
from cleaners import *
from getters import *
from collector import collect_gw, merge_gw


def parse_data():
    print(t('scraper.getting_data'))
    data = get_data()

    if not os.path.exists('data'):
        os.mkdir('data')

    f = open('data/gameweeks.json', 'w', encoding='utf-8')
    json.dump(data['events'], f, ensure_ascii=True, indent=2)
    f.close()

    season = '2019-20'
    base_filename = 'data/' + season + '/'
    
    print(t('scraper.parsing_summary'))
    parse_players(data["elements"], base_filename)
    
    gw_num = 0
    events = data["events"]
    for event in events:
        if event["is_current"] == True:
            gw_num = event["id"]
    
    print(t('scraper.cleaning_summary'))
    clean_players(base_filename + 'players_raw.csv', base_filename)
    
    print(t('scraper.getting_fixtures'))
    fixtures(base_filename)
    
    if gw_num == 0:
        print(t('scraper.getting_teams'))
        parse_team_data(data["teams"], base_filename)
    
    print(t('scraper.extracting_player_ids'))
    id_players(base_filename + 'players_raw.csv', base_filename)
    
    player_ids = get_player_ids(base_filename)
    num_players = len(data["elements"])
    player_base_filename = base_filename + 'players/'
    gw_base_filename = base_filename + 'gws/'
    
    print(t('scraper.extracting_player_data'))
    for i,name in player_ids.items():
        player_data = get_individual_player_data(i)
        parse_player_history(player_data["history_past"], player_base_filename, name, i)
        parse_player_gw_history(player_data["history"], player_base_filename, name, i)


def fixtures(base_filename):
    data = get_fixtures_data()
    parse_fixtures(data, base_filename)


def main():
    parse_data()


if __name__ == "__main__":
    bootstrap_language()
    start = time.time()
    main()
    finish = time.time()
    print(t('scraper.completed_in', seconds=round(finish-start, 2)))
