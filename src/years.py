def parse_years(years_text):
    if not years_text:
        return []

    result = []

    #Строчку в список
    for part in str(years_text).split(","):
        part = part.strip()
        if part:
            result.append(int(part))
    return result
