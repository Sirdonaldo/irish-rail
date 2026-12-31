import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import boto3

BASE = "http://api.irishrail.ie/realtime/realtime.asmx/"
BUCKET = "irish-rail-raw-sirdonaldo"
NOTEBOOK = "state/seen.txt"
NS = {"ir": "http://api.irishrail.ie/realtime/"}
FORMAT = "%Y%m%dT%H%M%SZ"

s3 = boto3.client("s3")


def get(endpoint, **params):
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    url = BASE + endpoint + "?" + query
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8-sig")


def save(key, text):
    s3.put_object(Bucket=BUCKET, Key=key, Body=text)


def read_notebook(now):
    try:
        obj = s3.get_object(Bucket=BUCKET, Key=NOTEBOOK)
    except s3.exceptions.NoSuchKey:
        return {}
    notes = {}
    for line in obj["Body"].read().decode().splitlines():
        parts = line.split(",")
        first_seen = parts[2] if len(parts) > 2 else now
        notes[f"{parts[0]},{parts[1]}"] = first_seen
    return notes


def save_notebook(notes):
    lines = [f"{train},{first_seen}" for train, first_seen in sorted(notes.items())]
    save(NOTEBOOK, "\n".join(lines))


def has_arrived(movements):
    for stop in ET.fromstring(movements).findall("ir:objTrainMovements", NS):
        if stop.findtext("ir:LocationType", namespaces=NS) == "D":
            return bool(stop.findtext("ir:Arrival", namespaces=NS))
    return False


def too_old(first_seen, now):
    age = datetime.strptime(now, FORMAT) - datetime.strptime(first_seen, FORMAT)
    return age > timedelta(hours=4)


def lambda_handler(event, context):
    now = datetime.now(timezone.utc).strftime(FORMAT)

    # Trains due at Dundalk
    reply = get("getStationDataByNameXML", StationDesc="Dundalk")
    save(f"raw/station/dundalk_{now}.xml", reply)

    # Write down new trains, with the time first seen
    notes = read_notebook(now)
    for train in ET.fromstring(reply).findall("ir:objStationData", NS):
        code = train.findtext("ir:Traincode", namespaces=NS).strip()
        date = train.findtext("ir:Traindate", namespaces=NS)
        notes.setdefault(f"{code},{date}", now)
    save_notebook(notes)

    # Fetch each train, then cross off the finished ones
    fetched = 0
    for item in sorted(notes):
        code, date = item.split(",")
        movements = get("getTrainMovementsXML", TrainId=code, TrainDate=date)
        save(f"raw/movements/{code}_{now}.xml", movements)
        fetched += 1
        if has_arrived(movements) or too_old(notes[item], now):
            del notes[item]
    save_notebook(notes)

    return {"fetched": fetched, "still_watching": len(notes)}