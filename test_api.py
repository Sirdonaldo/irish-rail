import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path 

BASE = "http://api.irishrail.ie/realtime/realtime.asmx/"

def get(endpoint, **params):
    r = requests.get(BASE + endpoint, params = params, timeout = 30)
    r.raise_for_status()
    return r.text

# Trains due at Dundalk in the next 90 minutes
reply = get("getStationDataByNameXML", StationDesc="Dundalk")


Path("data").mkdir(exist_ok=True)

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
file = Path("data") / f"dundalk_{stamp}.xml"
file.write_text(reply)
print("Saved", file)

# Every stop for one train
ns = {"ir": "http://api.irishrail.ie/realtime/"}
root = ET.fromstring(reply)

notebook = Path("data/seen.txt")
seen = set()
if notebook.exists():
    seen = set(notebook.read_text().splitlines())

# 1. Write down every train on the list
for train in root.findall("ir:objStationData", ns):
    code = train.findtext("ir:Traincode", namespaces=ns).strip()
    date = train.findtext("ir:Traindate", namespaces=ns)
    seen.add(f"{code},{date}")

notebook.write_text("\n".join(sorted(seen)))

# 2. Fetch every train in the notebook
for item in sorted(seen):
    code, date = item.split(",")
    movements = get("getTrainMovementsXML", TrainId=code, TrainDate=date)
    file = Path("data") / f"{code}_{stamp}.xml"
    file.write_text(movements)
    print("Saved", file)