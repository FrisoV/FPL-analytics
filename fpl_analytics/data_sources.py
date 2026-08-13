import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class SourceConfig:
    base_url: str
    api_key: str | None = None


class JsonApiClient:
    def __init__(self, config: SourceConfig):
        self.config = config

    def get(self, path: str, query: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.config.base_url.rstrip('/')}/{path.lstrip('/')}"
        if query:
            url = f"{url}?{urlencode(query)}"

        headers = {"Accept": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = "Bearer " + self.config.api_key

        request = Request(url=url, headers=headers, method="GET")
        with urlopen(request, timeout=20) as response:
            payload = response.read().decode("utf-8")
            return json.loads(payload)


class FplApiClient(JsonApiClient):
    def bootstrap(self) -> dict[str, Any]:
        return self.get("bootstrap-static/")

    def fixtures(self) -> dict[str, Any]:
        return self.get("fixtures/")


class FotmobClient(JsonApiClient):
    def player_stats(self, player_id: int) -> dict[str, Any]:
        return self.get("api/playerData", query={"id": player_id})


class SofaScoreClient(JsonApiClient):
    def player_stats(self, player_id: int) -> dict[str, Any]:
        return self.get(f"api/v1/player/{player_id}/statistics/overall")


class StatsAggregator:
    def __init__(
        self,
        fpl_client: FplApiClient,
        fotmob_client: FotmobClient,
        sofascore_client: SofaScoreClient,
    ):
        self.fpl_client = fpl_client
        self.fotmob_client = fotmob_client
        self.sofascore_client = sofascore_client

    def fetch_raw_player_data(self, player_id: int) -> dict[str, Any]:
        return {
            "fpl": self.fpl_client.bootstrap(),
            "fotmob": self.fotmob_client.player_stats(player_id),
            "sofascore": self.sofascore_client.player_stats(player_id),
        }
