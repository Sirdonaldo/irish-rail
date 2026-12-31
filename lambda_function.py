import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import boto3

BASE = "http://api.irishrail.ie/realtime/realtime.asmx/"
BUCKET = "irish-rail-raw-sirdonaldo"
NOTEBOOK = "state/seen.txt"

s3 = boto3.client("s3")


def get(endpoint, **params):
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    url = BASE + endpoint + "?" + query
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8-sig")


def save(key, text):
    s3.put_object(Bucket=BUCKET, Key=key, Body=text)


def read_notebook():
    try:
        obj = s3.get_object(Bucket=BUCKET, Key=NOTEBOOK)
    except s3.exceptions.NoSuchKey:
        return set()
    return set(obj["Body"].read().decode().splitlines())


def lambda_handler(event, context):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    # Trains due at Dundalk
    reply = get("getStationDataByNameXML", StationDesc="Dundalk")
    save(f"raw/station/dundalk_{stamp}.xml", reply)

    # Write down every train on the list
    ns = {"ir": "http://api.irishrail.ie/realtime/"}
    root = ET.fromstring(reply)
    seen = read_notebook()
    for train in root.findall("ir:objStationData", ns):
        code = train.findtext("ir:Traincode", namespaces=ns).strip()
        date = train.findtext("ir:Traindate", namespaces=ns)
        seen.add(f"{code},{date}")
    save(NOTEBOOK, "\n".join(sorted(seen)))

    # Fetch every train in the notebook
    for item in sorted(seen):
        code, date = item.split(",")
        movements = get("getTrainMovementsXML", TrainId=code, TrainDate=date)
        save(f"raw/movements/{code}_{stamp}.xml", movements)

    return {"trains": len(seen)}