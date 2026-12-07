from dataclasses import dataclass, field

#Разбивка на значения объекта, которые буду тащить из БД
@dataclass
class Indicator:
    id: str
    dataset: str
    code: str
    name: str
    unit: str
    topic: str
    years: list = field(default_factory=list)

#Разбивка на значения для одного геообъекта
@dataclass
class GeoPlace:
    id: str
    dataset: str
    name: str
    level: str
    code: str | None = None
    parent_id: str | None = None

#Поиск показателя
@dataclass
class SearchTopicIndicator:
    indicator_id: str
    name: str
    unit: str
    topic: str
    dataset: str
    score: float = 0.0 #для ранжирования и выдачи

#Геоединица из БД со значением
@dataclass
class GeoObject:
    place_id: str
    place_name: str
    value: float | None

#Все геообъекты для карты и статистики
@dataclass
class GeoObjects:
    indicator_id: str
    indicator_name: str
    unit: str
    year: int
    geo_level: str
    points: list = field(default_factory=list)


@dataclass
class YearValue:
    year: int
    value: float | None

#Весь временной ряд, собранный из YearValue
@dataclass
class YearsSeries:
    indicator_id: str
    indicator_name: str
    unit: str
    place_id: str
    place_name: str
    year_values: list = field(default_factory=list)

#Вытаскивание значения ключа и его ранга
@dataclass
class RankedValue:
    place_id: str
    place_name: str
    value: float | None
    rank: int

#Аналогия с YearsSeries
@dataclass
class Ranking:
    indicator_id: str
    indicator_name: str
    unit: str
    year: int
    geo_level: str
    places: list = field(default_factory=list)
