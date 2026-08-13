from dataclasses import dataclass


@dataclass(frozen=True)
class PlayerMetrics:
    player_id: int
    name: str
    position: str
    team: str
    price: float
    minutes: int
    expected_goals: float = 0.0
    expected_assists: float = 0.0
    shots_on_target: float = 0.0
    key_passes: float = 0.0
    clean_sheet_probability: float = 0.0
    fixture_difficulty: float = 3.0


@dataclass(frozen=True)
class SquadPlayer:
    player_id: int
    name: str
    position: str
    team: str
    price: float


@dataclass(frozen=True)
class TeamState:
    squad: tuple[SquadPlayer, ...]
    bank: float
