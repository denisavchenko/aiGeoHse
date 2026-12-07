from pathlib import Path
import shapefile
from shapely.geometry import shape
from shapely.ops import unary_union
from src.db import connect


#БДшка
GDB = Path(__file__).parent.parent / "!database" / "worldDBpoligons.gdb"

# Три уровня генерализации | 01 самый подробный
RUSSIAN_SHAPES = {
    "01": GDB / "rgnpol01",
    "05": GDB / "rgnpol05",
    "11": GDB / "rgnpol11",
}
WORLD_SHAPES = {
    "01": GDB / "cntpol01",
    "05": GDB / "cntpol05",
    "11": GDB / "cntpol11",
}

shape_cache = {}

#Иницилизация и прочтение БД шейпов
def read_shapes(path):
    rows = []
    with shapefile.Reader(str(path)) as reader:
        field_names = [f[0] for f in reader.fields[1:]]
        for shape_record in reader.iterShapeRecords():
            if shape_record.shape is None:
                continue
            if shape_record.shape.shapeType == shapefile.NULL:
                continue

            fields = dict(zip(field_names, shape_record.record))
            geometry = shape(shape_record.shape.__geo_interface__)
            if geometry.is_empty:
                continue

            rows.append({"fields": fields, "geometry": geometry})
    return rows

def region_name_to_place_id():
    connection = connect()
    mapping = {}
    rows = connection.execute(
        "SELECT id, name FROM regions WHERE level = 'subject'"
    )
    for row in rows:
        mapping[row["name"]] = "rf:" + str(row["id"])
    connection.close()
    return mapping

def is_russia(fields, detail):
    if detail == "11":
        return True
    if detail == "01":
        admin = (fields.get("admin") or "").strip()
        return admin == "Russia"
    if detail == "05":
        country = (fields.get("COUNTRY_NA") or "").strip()
        return country == "Россия" or country == "Russia"
    return False




#Дальше блоки для работы с полигонами рф и странами мира 

# ============================================================================
#                            Полигоны субъектов РФ
# ============================================================================

def load_russian_polygons(detail="11"):
    cache_key = "rf:" + detail
    if cache_key in shape_cache:
        return shape_cache[cache_key]

    path = RUSSIAN_SHAPES.get(detail)
    if path is None:
        return {}

    name_to_id = region_name_to_place_id()
    polygons = {}

    for row in read_shapes(path):
        fields = row["fields"]
        geometry = row["geometry"]

        if not is_russia(fields, detail):
            continue

        name = (fields.get("NAME_RUS") or "").strip()
        place_id = name_to_id.get(name)
        if place_id is None:
            continue

        if place_id in polygons:
            polygons[place_id] = unary_union([polygons[place_id], geometry])
        else:
            polygons[place_id] = geometry

    shape_cache[cache_key] = polygons
    return polygons


# ============================================================================
#                            Полигоны стран мира
# ============================================================================

def load_world_polygons(detail="01"):
    cache_key = "wdi:" + detail
    if cache_key in shape_cache:
        return shape_cache[cache_key]

    path = WORLD_SHAPES.get(detail)
    if path is None:
        return {}

    connection = connect()
    country_codes = set()
    for row in connection.execute("SELECT country_code FROM wdi_countries"):
        country_codes.add(row["country_code"])
    connection.close()

    #для остравов
    parts_by_place = {}
    for row in read_shapes(path):
        fields = row["fields"]
        geometry = row["geometry"]

        iso = (fields.get("ISO") or "").strip()
        if iso not in country_codes:
            continue

        place_id = "wdi:" + iso
        if place_id not in parts_by_place:
            parts_by_place[place_id] = []
        parts_by_place[place_id].append(geometry)

    polygons = {}
    for place_id, parts in parts_by_place.items():
        if len(parts) == 1:
            polygons[place_id] = parts[0]
        else:
            polygons[place_id] = unary_union(parts)

    shape_cache[cache_key] = polygons
    return polygons


# Уровень генерализации, для дальнейших настроек в вебе для смены зума, пока на будущее
def attach_polygons(layer, detail=None):
    if layer.geo_level == "subject":
        if detail is None:
            detail = "11"
        polygons = load_russian_polygons(detail)
    elif layer.geo_level == "country":
        if detail is None:
            detail = "01"
        polygons = load_world_polygons(detail)
    else:
        return []

    result = []
    for obj in layer.points:
        geometry = polygons.get(obj.place_id)
        if geometry is None:
            continue
        result.append(
            {
                "place_id": obj.place_id,
                "place_name": obj.place_name,
                "value": obj.value,
                "geometry": geometry,
            }
        )
    return result
