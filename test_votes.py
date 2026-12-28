import unittest

from src.analysis import voting_pairs
from src.loader import load_standings, load_votes, load_song_data


class EurovisionTests(unittest.TestCase):
    def test_scores(self):
        results = load_standings()
        self.assertEqual(len(results), 181)
        self.assertEqual(results.year.nunique(), 7)
        self.assertTrue((results.jury_score + results.televoting_score == results.total_score).all())
        songs = results.merge(load_song_data(), left_on=['year', 'contestant'],
                              right_on=['year', 'country'], validate='one_to_one')
        self.assertEqual(songs.song_name.count(), len(results))
        self.assertEqual(songs.nlargest(1, 'total_score').iloc[0].song_name, 'Amar pelos dois')

    def test_direction(self):
        votes = load_votes()
        self.assertEqual(len(votes), 5690)
        best = voting_pairs(votes).iloc[0]
        self.assertEqual((best.from_country, best.to_country, best.points), ('Malta', 'Italy', 136))
