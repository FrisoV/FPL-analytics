import unittest

from fpl_analytics.models import PlayerMetrics, SquadPlayer, TeamState
from fpl_analytics.predictor import compute_xpoints, suggest_transfers


class PredictorTests(unittest.TestCase):
    def test_compute_xpoints_applies_fixture_difficulty(self):
        easy_fixture = PlayerMetrics(
            player_id=1,
            name="A",
            position="MID",
            team="AAA",
            price=8.0,
            minutes=90,
            expected_goals=0.3,
            expected_assists=0.2,
            shots_on_target=1.0,
            key_passes=1.5,
            fixture_difficulty=2.0,
        )
        hard_fixture = PlayerMetrics(
            player_id=1,
            name="A",
            position="MID",
            team="AAA",
            price=8.0,
            minutes=90,
            expected_goals=0.3,
            expected_assists=0.2,
            shots_on_target=1.0,
            key_passes=1.5,
            fixture_difficulty=5.0,
        )

        self.assertGreater(compute_xpoints(easy_fixture), compute_xpoints(hard_fixture))

    def test_suggest_transfers_matches_position_budget_and_gain(self):
        team = TeamState(
            squad=(
                SquadPlayer(player_id=10, name="Old Mid", position="MID", team="BBB", price=6.5),
                SquadPlayer(player_id=20, name="Old Def", position="DEF", team="CCC", price=4.5),
            ),
            bank=0.5,
        )

        pool = [
            PlayerMetrics(
                player_id=11,
                name="New Mid",
                position="MID",
                team="DDD",
                price=7.0,
                minutes=90,
                expected_goals=0.4,
                expected_assists=0.3,
                shots_on_target=1.4,
                key_passes=2.0,
                fixture_difficulty=2.0,
            ),
            PlayerMetrics(
                player_id=21,
                name="Expensive Def",
                position="DEF",
                team="EEE",
                price=6.0,
                minutes=90,
                expected_goals=0.1,
                expected_assists=0.1,
                shots_on_target=0.5,
                key_passes=0.6,
                fixture_difficulty=2.0,
            ),
        ]

        suggestions = suggest_transfers(team, pool)

        self.assertEqual(len(suggestions), 1)
        self.assertEqual(suggestions[0].transfer_out.player_id, 10)
        self.assertEqual(suggestions[0].transfer_in.player_id, 11)
        self.assertGreater(suggestions[0].projected_gain, 0)


if __name__ == "__main__":
    unittest.main()
