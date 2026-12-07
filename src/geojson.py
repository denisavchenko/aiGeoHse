from shapely.geometry import mapping


#Тут просто формирую геоджейсон чтобы пробросить его в веб потом, название, значение
def features_to_geojson(features):
    geo_features = []

    for item in features:
        geometry = item.get("geometry")
        if geometry is None:
            continue

        geo_features.append(
            {
                "type": "Feature",
                "properties": {
                    "place_id": item.get("place_id"),
                    "place_name": item.get("place_name"),
                    "value": item.get("value"),
                },
                "geometry": mapping(geometry),
            }
        )

    return {
        "type": "FeatureCollection",
        "features": geo_features,
    }

def map_layer_to_geojson(layer, detail=None):
    from src.polygons import attach_polygons

    features = attach_polygons(layer, detail)
    return features_to_geojson(features)
