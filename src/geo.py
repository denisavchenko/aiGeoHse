from src.db import connect
from src.field_initialization import GeoPlace


# Вытаскиваю одну геоединицу
def get_place(place_id):
    dataset, code = place_id.split(":", 1)
    connection = connect()

    if dataset == "rf":
        row = connection.execute(
            "SELECT id, name, level FROM regions WHERE id = ?",
            (int(code),),
        ).fetchone()
        connection.close()

        if row is None:
            return None

        return GeoPlace(
            id="rf:" + str(row["id"]),
            dataset="rf",
            name=row["name"],
            level=row["level"] or "",
            code=str(row["id"]),
        )

    if dataset == "wdi":
        row = connection.execute(
            "SELECT country_code, country_name, country_name_ru FROM wdi_countries WHERE country_code = ?",
            (code,),
        ).fetchone()
        connection.close()

        if row is None:
            return None

        return GeoPlace(
            id="wdi:" + row["country_code"],
            dataset="wdi",
            name=row["country_name_ru"] or row["country_name"],
            level="country",
            code=row["country_code"],
        )

    connection.close()
    return None


# Вытаскиваю список геоединиц
def search_places(query, limit=10):
    connection = connect()
    results = []

    rows_rf = connection.execute(
        "SELECT id, name, level FROM regions WHERE name LIKE ? LIMIT ?",
        ("%" + query + "%", limit),
    ).fetchall()

    for row in rows_rf:
        results.append(
            GeoPlace(
                id="rf:" + str(row["id"]),
                dataset="rf",
                name=row["name"],
                level=row["level"] or "",
                code=str(row["id"]),
            )
        )

    left = limit - len(results)
    if left > 0:
        rows_wdi = connection.execute(
            """
            SELECT country_code, country_name, country_name_ru
            FROM wdi_countries
            WHERE country_name LIKE ?
               OR country_name_ru LIKE ?
            LIMIT ?
            """,
            ("%" + query + "%", "%" + query + "%", left),
        ).fetchall()

        for row in rows_wdi:
            results.append(
                GeoPlace(
                    id="wdi:" + row["country_code"],
                    dataset="wdi",
                    name=row["country_name_ru"] or row["country_name"],
                    level="country",
                    code=row["country_code"],
                )
            )

    connection.close()
    return results
