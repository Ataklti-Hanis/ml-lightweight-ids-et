"""Check every CSV file that appears in the 'incoming' folder."""
import shutil
import time
from pathlib import Path

import pandas as pd

from database import add_alerts, create_tables
from detector import detect, reload

INCOMING, DONE, FAILED = Path("incoming"), Path("processed"), Path("failed")


def ready(path):
    """A file is ready when its size has stopped changing."""
    size = path.stat().st_size
    time.sleep(2)
    return size > 0 and size == path.stat().st_size


def handle(path):
    try:
        reload()  # use the model that is active now
        data = pd.read_csv(path)
        found = detect(data)
        add_alerts(found)
        print(f"{path.name}: {len(data)} flows, {len(found)} alerts")
        target = DONE
    except (ValueError, OSError) as error:
        print(f"{path.name}: could not be checked. {error}")
        target = FAILED
    shutil.move(path, target / f"{int(time.time())}_{path.name}")


if __name__ == "__main__":
    for folder in (INCOMING, DONE, FAILED):
        folder.mkdir(exist_ok=True)
    create_tables()
    print("Watching the 'incoming' folder. Press Ctrl+C to stop.")
    try:
        while True:
            for path in sorted(INCOMING.glob("*.csv")):
                if ready(path):
                    handle(path)
            time.sleep(3)
    except KeyboardInterrupt:
        print("Stopped.")