# original author : https://github.com/vaastav
# source: https://github.com/vaastav/Fantasy-Premier-League

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from i18n import t
from i18n.cli import bootstrap_language

from getters import *
from parsers import *


def main(team_id):
    season = "19_20"
    output_folder = "data/team_data"
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    summary = get_entry_data(team_id)
    personal_data = get_entry_personal_data(team_id)
    num_gws = len(summary["current"])
    gws = get_entry_gws_data(team_id, num_gws)
    parse_entry_history(summary, output_folder)
    # parse_entry_leagues(personal_data, output_folder)
    parse_gw_entry_history(gws, output_folder)


if __name__ == '__main__':
    _, remaining = bootstrap_language()
    if len(remaining) != 2:
        print(t('scraper.teams_usage'))
        sys.exit(1)

    team_id = int(remaining[1])
    start = time.time()
    main(team_id)
    finish = time.time()
    print(t('scraper.took_seconds', seconds=round(finish-start, 2)))
