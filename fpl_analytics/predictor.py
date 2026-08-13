from dataclasses import dataclass

from .models import PlayerMetrics, SquadPlayer, TeamState


POSITION_WEIGHTS = {
    "GK": {"xg": 2.5, "xa": 2.0, "cs": 4.0, "shots": 0.2, "passes": 0.2},
    "DEF": {"xg": 5.5, "xa": 3.0, "cs": 4.0, "shots": 0.7, "passes": 0.4},
    "MID": {"xg": 5.0, "xa": 3.0, "cs": 1.0, "shots": 0.8, "passes": 0.5},
    "FWD": {"xg": 4.0, "xa": 3.0, "cs": 0.0, "shots": 1.0, "passes": 0.5},
}


@dataclass(frozen=True)
class TransferSuggestion:
    transfer_out: SquadPlayer
    transfer_in: PlayerMetrics
    projected_gain: float


def _difficulty_multiplier(fixture_difficulty: float) -> float:
    bounded = min(max(fixture_difficulty, 1.0), 5.0)
    return 1.2 - ((bounded - 1.0) * 0.1)


def compute_xpoints(metrics: PlayerMetrics) -> float:
    weights = POSITION_WEIGHTS.get(metrics.position)
    if not weights:
        raise ValueError(f"Unsupported position: {metrics.position}")

    minutes_factor = min(metrics.minutes, 90) / 90
    raw_points = (
        (metrics.expected_goals * weights["xg"])
        + (metrics.expected_assists * weights["xa"])
        + (metrics.clean_sheet_probability * weights["cs"])
        + (metrics.shots_on_target * weights["shots"])
        + (metrics.key_passes * weights["passes"])
        + 2.0
    )

    return round(raw_points * minutes_factor * _difficulty_multiplier(metrics.fixture_difficulty), 2)


def suggest_transfers(
    team_state: TeamState,
    player_pool: list[PlayerMetrics],
    top_n: int = 5,
) -> list[TransferSuggestion]:
    team_ids = {player.player_id for player in team_state.squad}
    candidate_pool = [candidate for candidate in player_pool if candidate.player_id not in team_ids]

    suggestions: list[TransferSuggestion] = []

    projections = {candidate.player_id: compute_xpoints(candidate) for candidate in candidate_pool}

    current_projections = {
        squad_member.player_id: compute_xpoints(
            PlayerMetrics(
                player_id=squad_member.player_id,
                name=squad_member.name,
                position=squad_member.position,
                team=squad_member.team,
                price=squad_member.price,
                minutes=90,
            )
        )
        for squad_member in team_state.squad
    }

    for transfer_out in team_state.squad:
        out_projection = current_projections[transfer_out.player_id]
        budget = transfer_out.price + team_state.bank

        for transfer_in in candidate_pool:
            if transfer_in.position != transfer_out.position:
                continue
            if transfer_in.price > budget:
                continue

            gain = projections[transfer_in.player_id] - out_projection
            if gain <= 0:
                continue

            suggestions.append(
                TransferSuggestion(
                    transfer_out=transfer_out,
                    transfer_in=transfer_in,
                    projected_gain=round(gain, 2),
                )
            )

    suggestions.sort(key=lambda suggestion: suggestion.projected_gain, reverse=True)
    return suggestions[:top_n]
