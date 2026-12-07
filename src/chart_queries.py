from src.db import connect
from src.catalog import get_indicator
from src.field_initialization import YearValue, YearsSeries, RankedValue, Ranking


# Вытаскивание значений для графиков, год, value, без рейнга
def get_time_series(indicator_id, place_id):
    indicator = get_indicator(indicator_id)
    if indicator is None:
        return None

    dataset, ind_code = indicator_id.split(":", 1)
    place_dataset, place_code = place_id.split(":", 1)
    if dataset != place_dataset:
        return None

    connection = connect()

    if dataset == "rf":
        place = connection.execute(
            "SELECT id, name FROM regions WHERE id = ?",
            (int(place_code),),
        ).fetchone()
        if place is None:
            connection.close()
            return None

        rows = connection.execute(
            """
            SELECT year, value FROM observations
            WHERE indicator_id = ? AND region_id = ?
            ORDER BY year
            """,
            (int(ind_code), int(place_code)),
        ).fetchall()
        connection.close()

        year_values = []
        for row in rows:
            year_values.append(YearValue(year=row["year"], value=row["value"]))

        return YearsSeries(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            place_id=place_id,
            place_name=place["name"],
            year_values=year_values,
        )

    if dataset == "wdi":
        place = connection.execute(
            """
            SELECT country_code, country_name, country_name_ru
            FROM wdi_countries WHERE country_code = ?
            """,
            (place_code,),
        ).fetchone()
        if place is None:
            connection.close()
            return None

        rows = connection.execute(
            """
            SELECT year, value FROM wdi_observations
            WHERE indicator_code = ? AND country_code = ?
            ORDER BY year
            """,
            (ind_code, place_code),
        ).fetchall()
        connection.close()

        year_values = []
        for row in rows:
            year_values.append(YearValue(year=row["year"], value=row["value"]))

        return YearsSeries(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            place_id=place_id,
            place_name=place["country_name_ru"] or place["country_name"],
            year_values=year_values,
        )

    connection.close()
    return None


# Формирование рейтинга за time с valie
def get_ranking(indicator_id, year, limit=20):
    indicator = get_indicator(indicator_id)
    if indicator is None:
        return None

    dataset, code = indicator_id.split(":", 1)
    connection = connect()

    if dataset == "rf":
        rows = connection.execute(
            """
            SELECT r.id, r.name, o.value
            FROM observations o
            JOIN regions r ON r.id = o.region_id
            WHERE o.indicator_id = ?
              AND o.year = ?
              AND r.level = 'subject'
            ORDER BY o.value DESC
            LIMIT ?
            """,
            (int(code), int(year), int(limit)),
        ).fetchall()
        connection.close()

        places = []
        rank = 1
        for row in rows:
            places.append(
                RankedValue(
                    place_id="rf:" + str(row["id"]),
                    place_name=row["name"],
                    value=row["value"],
                    rank=rank,
                )
            )
            rank = rank + 1

        return Ranking(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            year=int(year),
            geo_level="subject",
            places=places,
        )

    if dataset == "wdi":
        rows = connection.execute(
            """
            SELECT c.country_code, c.country_name, c.country_name_ru, o.value
            FROM wdi_observations o
            JOIN wdi_countries c ON c.country_code = o.country_code
            WHERE o.indicator_code = ?
              AND o.year = ?
            ORDER BY o.value DESC
            LIMIT ?
            """,
            (code, int(year), int(limit)),
        ).fetchall()
        connection.close()

        places = []
        rank = 1
        for row in rows:
            places.append(
                RankedValue(
                    place_id="wdi:" + row["country_code"],
                    place_name=row["country_name_ru"] or row["country_name"],
                    value=row["value"],
                    rank=rank,
                )
            )
            rank = rank + 1

        return Ranking(
            indicator_id=indicator.id,
            indicator_name=indicator.name,
            unit=indicator.unit,
            year=int(year),
            geo_level="country",
            places=places,
        )

    connection.close()
    return None
