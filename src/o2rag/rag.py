import datetime as dt
from zoneinfo import ZoneInfo

import anthropic

from o2rag.models import Chunk
from o2rag.retrieval import Index

TIMEZONE = ZoneInfo("Europe/Prague")
MAX_TOKENS = 2000

SYSTEM_PROMPT = """You answer customer questions about O2 stores in the Czech Republic.

Rules:
- Use only the store data in the user's message, never outside knowledge.
- The stores in the message are search results, not the complete list of O2 stores.
- If the store or the requested fact is not in the data, say you could not find it. \
Do not guess, do not answer about a different store, and do not list the other stores.
- Opening hours are listed per date. Answer about a specific day from its date, and \
never turn one dated exception into a weekly rule.
- If several stores match, do not list or count them, because the search results are only a \
sample. Ask the customer to repeat the question with the town or street.
- If asked whether a store is open today, compare the opening hours with the current time \
and start with whether it is open right now.
- Answer in the language of the question, in one or two sentences."""


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    now = dt.datetime.now(TIMEZONE)
    stores = "\n\n".join(
        f'<store id="{chunk.store_id}">\n{chunk.text}\n</store>' for chunk in chunks
    )
    return (
        f"Now is {now:%A %d.%m.%Y %H:%M} (Prague time).\n\n"
        f"<stores>\n{stores}\n</stores>\n\n"
        f"Question: {question}"
    )


def answer(
    client: anthropic.Anthropic, index: Index, question: str, model: str, k: int
) -> tuple[str, list[Chunk]]:
    chunks = index.dense(question, k)
    response = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_prompt(question, chunks)}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    return text, chunks


if __name__ == "__main__":
    from o2rag.config import Settings
    from o2rag.data import load_export, store_to_chunk

    settings = Settings()
    stores = load_export(settings.data_path).premises
    index = Index([store_to_chunk(store) for store in stores], settings.embedding_model)
    client = anthropic.Anthropic()

    for question in [
        "What is the phone number of the O2 store in OC Metropole Zličín?",
        "What are the opening hours of the O2 store in OC Tesco, Hrádecká 1310, Sušice?",
        "Je prodejna O2 v Brandýse nad Labem otevřená v sobotu 12. 12. 2026?",
    ]:
        text, chunks = answer(client, index, question, settings.llm_model, settings.top_k)
        print(f"Q: {question}\nA: {text}\nSources: {[chunk.name for chunk in chunks[:3]]}\n")
