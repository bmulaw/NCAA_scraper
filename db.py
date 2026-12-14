import os
import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
from pydantic import BaseModel, ValidationError

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "march_madness")
_db = None


def check(df: pd.DataFrame, model_cls: type[BaseModel], key_fields: list[str]):
    """DataFrame -> (good models, bad rows). Deduplicates on key_fields."""
    good, bad, seen = [], [], set()
    records = df.where(pd.notnull(df), None).to_dict(orient="records")

    for row in records:
        key = tuple(str(row.get(k)) for k in key_fields)
        if key in seen:
            continue
        seen.add(key)
        clean_row = {k: v for k, v in row.items() if v is not None}
        try:
            good.append(model_cls(**clean_row))
        except ValidationError:
            bad.append(row)
    return good, bad


def open_database():
    """Connect to MongoDB and return the cached database. Raises an error at once if MongoDB is not running."""
    global _db
    if _db is None:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        _db = client[DB_NAME]
    return _db


def save(
    df: pd.DataFrame,
    collection_name: str,
    model_class: type[BaseModel],
    key_fields: list[str],
) -> tuple[dict, list[dict]]:
    """Validate the DataFrame and save valid rows in collection_name. Returns counts (new, updated, total) and bad rows.
    collection_name: one document per unique key_fields combination, with its latest stats."""

    db = open_database()
    good, bad = check(df, model_class, key_fields)

    if not good:
        counts = {"new": 0, "updated": 0, "total": 0}
        print(f"[{collection_name}] No valid rows to save. Rejected: {len(bad)}")
        return counts, bad

    operations = []
    for item in good:
        doc = item.model_dump(by_alias=True)
        doc_id = "_".join(str(doc[k]) for k in key_fields)
        operations.append(
            UpdateOne(
                {"_id": doc_id},
                {"$set": doc},
                upsert=True,
            )
        )

    result = db[collection_name].bulk_write(operations, ordered=False)
    counts = {
        "new": result.upserted_count,
        "updated": result.modified_count,
        "total": len(good),
    }
    print(
        f"[{collection_name}] Upserted (new): {counts['new']}, "
        f"Modified: {counts['updated']}, Valid: {counts['total']}, Rejected: {len(bad)}"
    )
    return counts, bad
