from src.db import connect
from src.catalog import get_indicator
from src.field_initialization import GeoObject, GeoObjects

#Передача списка геообъектов и года(или годов) для карты
def get_map_layer(indicator_id, year):
    indicator = get_indicator(indicator_id)
    if indicator is None:
        return None

    dataset, code = indicator_id.split(":", 1)
    connection = connect()
    poligons= []

    if dataset == "rf":
        rows = connection.execute(
            """
            SELECT r.id, r.name, o.value
            FROM observations o
            JOIN regions r ON r.id = o.region_id
            WHERE o.indicator_id = ?
              AND o.year = ?
              AND r.level = 'subject'
            ORDER BY r.name
            """,
            (int(code), int(year)),
        ).fetchall()

        for row in rows:
            poligons.append(
                GeoObject(
                    place_id="rf:" + str(row["id"]),
                    place_name=row["name"],
                    value=row["value"],
                )
            )

        connection.close()
        return GeoObjects(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            year=int(year),
            geo_level="subject",
            poligons=poligons,
        )

    if dataset == "wdi":
        rows = connection.execute(
            """
            SELECT c.country_code, c.country_name, c.country_name_ru, o.value
            FROM wdi_observations o
            JOIN wdi_countries c ON c.country_code = o.country_code
            WHERE o.indicator_code = ?
              AND o.year = ?
            ORDER BY c.country_name
            """,
            (code, int(year)),
        ).fetchall()

        for row in rows:
            poligons.append(
                GeoObject(
                    place_id="wdi:" + row["country_code"],
                    place_name=row["country_name_ru"] or row["country_name"],
                    value=row["value"],
                )
            )

        connection.close()
        return GeoObjects(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            year=int(year),
            geo_level="country",
            poligons=poligons,
        )

    connection.close()
    return None
