from __future__ import annotations

import json

from db import get_db
from queries import demo
from schema import create_collections
from seed_data import seed


def main() -> None:
    db = get_db()
    create_collections(db)
    counts = seed(db)
    print("Завантажено:", counts)
    result = demo(db)
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
