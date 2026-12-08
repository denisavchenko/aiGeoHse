from dataclasses import dataclass


# Спека для карты
@dataclass
class MapSpec:
    indicator_id: str
    year: int
    detail: str = "11"
    title: str | None = None


# Спека для графика
@dataclass
class ChartSpec:
    chart_type: str
    indicator_id: str
    place_id: str | None = None
    year: int | None = None
    limit: int = 10
    title: str | None = None
