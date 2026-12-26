import requests

BASE = "http://api.irishrail.ie/realtime/realtime.asmx/"

def get(endpoint, **params):
    r = requests.get(BASE + endpoint, params = params, timeout = 30)
    r.raise_for_status()
    return r.text

# Trains due at Dundalk in the next 90 minutes
print(get("getStationDataByNameXML", StationDesc="Dundalk"))

