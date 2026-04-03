from src.engine.asset_agent import AssetAgent, AssetSnapshot


class AssetManager:
    def __init__(self) -> None:
        self.agents: dict[str, AssetAgent] = {}

    def add_agent(self, agent: AssetAgent) -> None:
        self.agents[agent.asset_id] = agent

    def get_agent(self, asset_id: str) -> AssetAgent | None:
        return self.agents.get(asset_id)

    def step(self, comms_qualities: dict[str, float] | None = None) -> list[dict]:
        all_events: list[dict] = []
        for asset_id, agent in self.agents.items():
            cq = 1.0
            if comms_qualities is not None and asset_id in comms_qualities:
                cq = comms_qualities[asset_id]
            events = agent.tick(comms_quality=cq)
            all_events.extend(events)
        return all_events

    def get_all_snapshots(self) -> list[AssetSnapshot]:
        return [agent.to_snapshot() for agent in self.agents.values()]

    def get_positions(self) -> dict[str, tuple[float, float]]:
        return {asset_id: agent.pos for asset_id, agent in self.agents.items()}
