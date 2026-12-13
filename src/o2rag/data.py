from pathlib import Path

from o2rag.models import Chunk, Store, StoreExport

DEFAULT_DESCRIPTION = "Prodejna O2"


def load_export(path: Path) -> StoreExport:
    return StoreExport.model_validate_json(path.read_text(encoding="utf-8"))


def format_note(store: Store) -> str | None:
    if store.description == DEFAULT_DESCRIPTION:
        return None

    return f"Poznámka: {store.description}"


def format_hours(store: Store) -> str:
    times = []

    for day in store.opening_hours_raw:
        hours = "zavřeno" if day.status == "Zavřeno" else f"{day.from_}-{day.to}"
        times.append(f"{day.date.strftime('%d.%m.%Y')} {day.name}: {hours}")

    return "\n".join(times)


def store_to_chunk(store: Store) -> Chunk:
    phones = ", ".join(f"+{phone.country_code} {phone.number}" for phone in store.phones)
    emails = ", ".join(email.email for email in store.emails)

    lines = [
        f"Prodejna: {store.name}",
        f"Telefon: {phones}" if phones else None,
        f"Email: {emails}" if emails else None,
        format_note(store),
        "Otevírací doba:",
        format_hours(store),
    ]

    return Chunk(
        store_id=store.id,
        name=store.name,
        text="\n".join(line for line in lines if line),
    )


if __name__ == "__main__":
    from o2rag.config import Settings

    settings = Settings()

    export = load_export(settings.data_path)
    print(f"Loaded {len(export.premises)} stores from {settings.data_path}")

    print(f"Store with no phones: {[store.name for store in export.premises if not store.phones]}")

    chunks = [store_to_chunk(store) for store in export.premises]
    print(f"Created {len(chunks)} chunks from the loaded stores")

    for chunk in chunks:
        print(f"Prodejna {chunk.store_id} - {chunk.name}:")
        print("-" * 40)
        print(chunk.text)
        print()
