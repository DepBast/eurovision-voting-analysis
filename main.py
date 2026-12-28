# main.py
import os, sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from src.loader import (load_contest_data, load_country_data, load_song_data,
                         load_votes, load_poll_results, load_standings)
from src.analysis import (get_winners, wins_by_country, total_points_by_country,
                           jury_vs_televote_comparison, voting_pairs,
                           regional_voting_bias, poll_vs_official)
from src.visualizations import build_dashboard

print("=" * 50)
print("  EUROVISION DATA ANALYSIS")
print("=" * 50)

contest   = load_contest_data()
countries_df = load_country_data()
votes     = load_votes()
polls     = load_poll_results()
songs = load_song_data()[['year', 'country', 'artist_name', 'song_name']]
standings = load_standings().merge(
    songs.rename(columns={'country': 'contestant'}),
    on=['year', 'contestant'], how='left', validate='one_to_one'
)

winners   = get_winners(standings)
wins      = wins_by_country(standings)
pts       = total_points_by_country(standings)
jt        = jury_vs_televote_comparison(standings)
pairs     = voting_pairs(votes)
bias      = regional_voting_bias(votes, countries_df)
poll_comp = poll_vs_official(polls, standings)

build_dashboard(
    winners=winners,
    wins=wins,
    points=pts,
    standings=standings,
    jt=jt,
    pairs=pairs,
    bias=bias,
    poll_comp=poll_comp,
    countries=['Sweden', 'Italy', 'France', 'Ukraine', 'Portugal', 'Switzerland']
)