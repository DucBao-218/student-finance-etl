from app.config import Settings
from app.db.session import Database


def main():
    db = Database(Settings())
    try:
        db.initialize()
        print("Target schema initialized. Existing business data is preserved.")
    finally:
        db.dispose()


if __name__ == "__main__":
    main()
