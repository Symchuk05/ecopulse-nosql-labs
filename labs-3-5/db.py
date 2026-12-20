from __future__ import annotations

import os

try:
    from pymongo import MongoClient
except ImportError:
    MongoClient = None

try:
    import mongomock
except ImportError:
    mongomock = None


def get_client():
    if os.getenv("ECOPULSE_MONGO_MOCK") == "1" or MongoClient is None:
        if mongomock is None:
            raise RuntimeError("mongomock не встановлено")
        return mongomock.MongoClient()
    uri = os.getenv("ECOPULSE_MONGO_URI", "mongodb://127.0.0.1:27017")
    return MongoClient(uri, serverSelectionTimeoutMS=3000)


def get_db(client=None):
    client = client or get_client()
    return client[os.getenv("ECOPULSE_MONGO_DB", "ecopulse")]
