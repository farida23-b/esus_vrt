from app.core.config import settings


def get_university_options() -> list[str]:
    unique_options: list[str] = []
    seen_options: set[str] = set()

    for option in settings.university_options:
        normalized_option = option.strip()
        if not normalized_option:
            continue

        lookup_key = normalized_option.casefold()
        if lookup_key in seen_options:
            continue

        seen_options.add(lookup_key)
        unique_options.append(normalized_option)

    return unique_options

UNIVERSITY_OPTIONS = get_university_options()
