import getpass
import os
import threading
import webbrowser

from sqlalchemy import text
from werkzeug.serving import make_server


def main():
    if not os.environ.get("PGPASSWORD"):
        password = getpass.getpass("PostgreSQL password: ")
        if not password:
            raise SystemExit("A PostgreSQL password is required.")
        os.environ["PGPASSWORD"] = password

    from app import app, engine

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    host = "127.0.0.1"
    port = int(os.environ.get("SMART_CAR_PORT", "5000"))
    server = make_server(host, port, app)
    url = f"http://{host}:{port}"

    print(f"Smart Car Marketplace is running at {url}")
    print("Keep this window open while using the app. Press Ctrl+C to stop.")
    threading.Timer(1, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Smart Car Marketplace.")
    finally:
        server.server_close()
        engine.dispose()


if __name__ == "__main__":
    main()
