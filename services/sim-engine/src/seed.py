import json
import httpx

BASE_URL = "http://localhost:8000/api/v1"


def main():
    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        mission = client.post("/missions", json={"name": "Demo Mission Alpha", "seed": 42}).json()
        mission_id = mission["id"]
        print(f"Created mission: {mission_id}")

        teams_spec = [
            {"name": "ISR-Team-1", "type": "isr"},
            {"name": "Relay-Team-1", "type": "relay"},
            {"name": "Decoy-Team-1", "type": "decoy"},
        ]
        teams = {}
        for spec in teams_spec:
            t = client.post("/teams", json={"mission_id": mission_id, **spec}).json()
            teams[spec["name"]] = t["id"]
            print(f"Created team: {spec['name']} -> {t['id']}")

        asset_specs = []
        for i in range(1, 16):
            asset_specs.append({
                "name": f"Scout-{i}",
                "asset_class": "scout",
                "team_id": teams["ISR-Team-1"],
                "speed": 8.0,
                "range_m": 40000.0,
                "battery_capacity": 1.0,
            })
        for i in range(1, 11):
            asset_specs.append({
                "name": f"Relay-{i}",
                "asset_class": "relay",
                "team_id": teams["Relay-Team-1"],
                "speed": 3.0,
                "range_m": 80000.0,
                "battery_capacity": 1.0,
            })
        for i in range(1, 6):
            asset_specs.append({
                "name": f"Observer-{i}",
                "asset_class": "observer",
                "team_id": teams["Decoy-Team-1"],
                "speed": 6.0,
                "range_m": 60000.0,
                "battery_capacity": 1.0,
            })
        for spec in asset_specs:
            a = client.post("/assets", json=spec).json()
            print(f"Created asset: {spec['name']} -> {a['id']}")

        objectives_spec = [
            {"type": "search_sector", "description": "Search sector B2-D4", "priority": 1,
             "region_geojson": json.dumps({"type": "Polygon", "coordinates": [[[20, 20], [40, 20], [40, 40], [20, 40], [20, 20]]]})},
            {"type": "confirm_contact", "description": "Confirm detected contact", "priority": 2},
            {"type": "maintain_relay", "description": "Maintain relay chain coverage", "priority": 1},
            {"type": "preserve_reserve", "description": "Preserve 30% battery reserve", "priority": 3},
        ]
        for spec in objectives_spec:
            o = client.post("/objectives", json={"mission_id": mission_id, **spec}).json()
            print(f"Created objective: {spec['type']} -> {o['id']}")

        constraints_spec = [
            {"type": "battery_reserve", "params_json": json.dumps({"min_pct": 0.3}), "is_hard": True},
            {"type": "no_fly", "params_json": json.dumps({"center_x": 50, "center_y": 50, "radius_m": 10}), "is_hard": True},
        ]
        for spec in constraints_spec:
            c = client.post("/constraints", json={"mission_id": mission_id, **spec}).json()
            print(f"Created constraint: {spec['type']} -> {c['id']}")

        threat_zones_spec = [
            {"type": "exclusion", "center_x": 60.0, "center_y": 40.0, "radius_m": 8.0, "intensity": 1.0},
            {"type": "signal_degradation", "center_x": 30.0, "center_y": 70.0, "radius_m": 15.0, "intensity": 0.7},
        ]
        for spec in threat_zones_spec:
            tz = client.post("/threat-zones", json={"mission_id": mission_id, **spec}).json()
            print(f"Created threat zone: {spec['type']} -> {tz['id']}")

    print("\nSeed complete.")


if __name__ == "__main__":
    main()
