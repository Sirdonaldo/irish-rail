import requests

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