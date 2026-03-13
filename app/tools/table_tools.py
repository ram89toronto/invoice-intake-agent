import tabula


def extract_all_tables(pdf_path: str) -> list:
    tables = tabula.read_pdf(
        pdf_path,
        pages="all",
        multiple_tables=True,
        stream=True,
        guess=True,
    )
    return tables


def extract_tables_from_pages(pdf_path: str, pages: str) -> list:
    tables = tabula.read_pdf(
        pdf_path,
        pages=pages,
        multiple_tables=True,
        stream=True,
        guess=True,
    )
    return tables


def preview_tables(tables: list, max_rows: int = 10) -> None:
    for i, table in enumerate(tables, start=1):
        print(f"\n--- TABLE {i} ---")
        print(table.head(max_rows).to_string(index=False))
        print()


def extract_line_item_tables(pdf_path: str) -> list:
    return tabula.read_pdf(
        pdf_path,
        pages="3-5",
        multiple_tables=True,
        stream=True,
        guess=True,
    )


def extract_tax_tables(pdf_path: str) -> list:
    return tabula.read_pdf(
        pdf_path,
        pages="5",
        multiple_tables=True,
        stream=True,
        guess=True,
    )