from fastapi import APIRouter

from src.replay.metrics import MetricsCalculator

router = APIRouter(prefix="/api/v1/metrics", tags=["metrics"])

calculator = MetricsCalculator()


@router.get("/{mission_id}")
async def get_metrics(mission_id: str):
    kpis = calculator.mission_kpis(mission_id)
    comms_ts = calculator.comms_quality_timeseries(mission_id)
    survival = calculator.asset_survival_curve(mission_id)
    return {
        "kpis": kpis.to_dict(),
        "comms_ts": comms_ts,
        "survival_curve": survival,
    }
