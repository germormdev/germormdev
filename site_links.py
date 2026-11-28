"""Адреса, на которые витрина ведёт из нескольких генераторов (один источник, common.md §3а).

Руководство автопарка для транспортной компании (задание German 28.11.2026) — раздел `fleet-company` справки
help.vecturabook.com и его PDF; страницу и PDF собирает tools/help/build_site.py дерева программы (GUIDES), имя файла там же."""

HELP = "https://help.vecturabook.com"
GUIDE_SLUG = "fleet-company"
GUIDE_PDF = "VecturaBook-fleet-guide"


def fleet_guide(lang):
    """(страница руководства, PDF) на языке страницы витрины (en, ru, he — те же коды, что у справки)."""
    page = f"{HELP}/{lang}/{GUIDE_SLUG}/"
    return page, f"{page}{GUIDE_PDF}-{lang}.pdf"
