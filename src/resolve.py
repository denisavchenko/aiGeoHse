from src.map_queries import get_map_layer
from src.chart_queries import get_time_series, get_ranking
from src.geojson import map_layer_to_geojson


#geojson для Leaflet
def resolve_map(spec):
    layer = get_map_layer(spec.indicator_id, spec.year)
    if layer is None:
        return None

    title = spec.title
    if title is None:
        title = layer.indicator_name + " (" + str(spec.year) + ")"

    result = {}
    result["title"] = title
    result["indicator_id"] = layer.indicator_id
    result["indicator_name"] = layer.indicator_name
    result["unit"] = layer.unit
    result["year"] = layer.year
    result["geo_level"] = layer.geo_level
    result["detail"] = spec.detail
    result["geojson"] = map_layer_to_geojson(layer, spec.detail)
    return result


#Спека
def resolve_chart(spec):
    chart_type = (spec.chart_type or "").lower()
    if chart_type in ("line", "area"):
        if spec.place_id is None:
            return None

        series = get_time_series(spec.indicator_id, spec.place_id)
        if series is None:
            return None

        title = spec.title
        if title is None:
            title = series.indicator_name + " — " + series.place_name

        result = {}
        result["chart_type"] = chart_type
        result["title"] = title
        result["indicator_id"] = series.indicator_id
        result["indicator_name"] = series.indicator_name
        result["unit"] = series.unit
        result["place_id"] = series.place_id
        result["place_name"] = series.place_name
        result["year_values"] = series.year_values
        return result

    #Для построения графика
    if chart_type in ("bar", "barh", "pie"):
        if spec.year is None:
            return None

        ranking = get_ranking(spec.indicator_id, spec.year, limit=spec.limit)
        if ranking is None:
            return None

        title = spec.title
        if title is None:
            title = ranking.indicator_name + " (" + str(spec.year) + ")"

        result = {}
        result["chart_type"] = chart_type
        result["title"] = title
        result["indicator_id"] = ranking.indicator_id
        result["indicator_name"] = ranking.indicator_name
        result["unit"] = ranking.unit
        result["year"] = ranking.year
        result["geo_level"] = ranking.geo_level
        result["places"] = ranking.places
        return result

    return None
