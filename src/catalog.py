from src.db import connect
from src.years import parse_years
from src.field_initialization import Indicator, SearchTopicIndicator


def get_indicator(indicator_id):
    dataset, code = indicator_id.split(":", 1)
    connection = connect()

    if dataset == "rf":
        row = connection.execute("SELECT id, name, unit, topic, years FROM indicators WHERE id = ?", (int(code),),).fetchone()
        connection.close()

        if row is None:
            return None

        return Indicator(
            id="rf:" + str(row["id"]),
            dataset="rf",
            code=str(row["id"]),
            name=row["name"],
            unit=row["unit"] or "",
            topic=row["topic"] or "",
            years=parse_years(row["years"]),
        )

    if dataset == "wdi":
        row = connection.execute("""SELECT indicator_code, indicator_name, indicator_name_ru,
                   unit, unit_ru, topic, topic_ru, years FROM wdi_indicators WHERE indicator_code = ? """, (code,),).fetchone()
        connection.close()

        if row is None:
            return None

        return Indicator(
            id="wdi:" + row["indicator_code"],
            dataset="wdi",
            code=row["indicator_code"],
            name=row["indicator_name_ru"] or row["indicator_name"],
            unit=row["unit_ru"] or row["unit"] or "",
            topic=row["topic_ru"] or row["topic"] or "",
            years=parse_years(row["years"]),
        )

    connection.close()
    return None


def search_indicators(query, limit=10):
    # ищем и в РФ, и в WDI
    connection = connect()
    results = []

    # Россия
    rows_rf = connection.execute("""SELECT id, name, unit, topic FROM indicators WHERE name LIKE ? LIMIT ? """, ("%" + query + "%", limit),).fetchall()

    for row in rows_rf:
        results.append(
            SearchTopicIndicator(
                indicator_id="rf:" + str(row["id"]),
                name=row["name"],
                unit=row["unit"] or "",
                topic=row["topic"] or "",
                dataset="rf",
                score=1.0,
            )
        )

    # Мир (WDI)
    left = limit - len(results)
    if left > 0:
        rows_wdi = connection.execute(
            """
            SELECT indicator_code, indicator_name, indicator_name_ru,
                   unit, unit_ru, topic, topic_ru
            FROM wdi_indicators
            WHERE indicator_name LIKE ?
               OR indicator_name_ru LIKE ?
            LIMIT ?
            """,
            ("%" + query + "%", "%" + query + "%", left),
        ).fetchall()

        for row in rows_wdi:
            results.append(
                SearchTopicIndicator(
                    indicator_id="wdi:" + row["indicator_code"],
                    name=row["indicator_name_ru"] or row["indicator_name"],
                    unit=row["unit_ru"] or row["unit"] or "",
                    topic=row["topic_ru"] or row["topic"] or "",
                    dataset="wdi",
                    score=1.0,
                )
            )

    connection.close()
    return results
