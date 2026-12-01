import json
import logging
import os
import signal
import time
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from bird_screen import draw_birds, draw_face

station_id = os.environ.get("BIRDWEATHER_STATION_ID", "")
if not station_id.isascii() or not station_id.isdigit() or int(station_id) <= 0:
    raise SystemExit("Set BIRDWEATHER_STATION_ID to a positive numeric station ID.")
STATION = int(station_id)
ZONE = ZoneInfo(os.environ.get("BIRDWEATHER_TIMEZONE", "UTC"))
CACHE = Path(__file__).parent / f"birdweather-{STATION}.json"

def battery_voltage():
    # Both 1200 mAh PiSugar 2 variants use the IP5209 voltage registers.
    import smbus
    bus = smbus.SMBus(1)
    try:
        low = bus.read_byte_data(0x75, 0xA2)
        high = bus.read_byte_data(0x75, 0xA3)
    finally:
        bus.close()
    raw = ((high & 0x3F) << 8) | low
    magnitude = 0x4000 - raw if raw & 0x2000 else raw
    voltage = (2600 + magnitude * 0.26855) / 1000
    if not 2.7 <= voltage <= 4.5:
        raise ValueError(f"Unexpected PiSugar voltage {voltage:.2f}")
    return voltage


# PiSugar IP5209 reference curve, from pisugar-core/src/ip5209.rs.
CURVE = [(3.10, 0), (3.49, 3.2), (3.52, 6.5), (3.66, 10), (3.79, 25.5),
         (3.86, 40), (3.92, 65), (4.00, 80), (4.05, 95), (4.16, 100)]


def estimated_percent(volts):
    if volts <= CURVE[0][0]:
        return 0
    for (v0, p0), (v1, p1) in zip(CURVE, CURVE[1:]):
        if volts <= v1:
            return round(p0 + (volts - v0) * (p1 - p0) / (v1 - v0))
    return 100


def detections():
    url = f"https://app.birdweather.com/api/v1/stations/{STATION}/detections?limit=100&order=desc"
    request = Request(url, headers={"User-Agent": "Bird-station-display/1.0"})
    with urlopen(request, timeout=12) as response:
        payload = json.load(response)
    if payload.get("success") is not True or not isinstance(payload.get("detections"), list):
        raise ValueError("BirdWeather returned an invalid detection list")
    latest = {}
    for row in payload["detections"]:
        species = row.get("species") or {}
        if row.get("stationId") != STATION or species.get("classification") not in {"avian", "bat"}:
            continue
        name = species.get("commonName") or species.get("scientificName")
        if name and row.get("timestamp"):
            observed = datetime.fromisoformat(row["timestamp"]).astimezone(ZONE)
            if name not in latest or observed > latest[name][0]:
                latest[name] = (observed, species["classification"])
    items = sorted(latest.items(), key=lambda item: item[1][0], reverse=True)[:3]
    return [[name, ts.isoformat(), kind] for name, (ts, kind) in items]


def station_data():
    try:
        previous = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        previous = {"rows": [], "checked": None}
    try:
        rows = detections()
    except (OSError, ValueError) as error:
        logging.warning("BirdWeather unavailable: %s", error)
        return previous, False, False
    fresh = False
    if rows:
        latest = datetime.fromisoformat(rows[0][1])
        if previous["rows"]:
            fresh = latest > datetime.fromisoformat(previous["rows"][0][1])
        else:
            fresh = 0 <= (datetime.now(ZONE) - latest).total_seconds() <= 180
    saved = {"rows": rows, "checked": datetime.now(ZONE).isoformat()}
    temp = CACHE.with_suffix(".tmp")
    temp.write_text(json.dumps(saved))
    temp.replace(CACHE)
    return saved, True, fresh


def stop_refresh(signum, frame):
    raise SystemExit(0)


def main():
    started = time.monotonic()
    signal.signal(signal.SIGTERM, stop_refresh)
    data, online, fresh = station_data()
    rows = [(name, datetime.fromisoformat(ts).strftime("%b %d %H:%M"))
            for name, ts, *_ in data["rows"]]
    try:
        volts = battery_voltage()
        battery = f"~{estimated_percent(volts)}%  {volts:.2f} V"
    except (OSError, ValueError) as error:
        logging.warning("PiSugar unavailable: %s", error)
        battery = "Battery unavailable"
    if online:
        checked = datetime.fromisoformat(data["checked"]).strftime("%H:%M")
        state = "Updated " + checked
    elif data["checked"]:
        state = "Offline · cached"
    else:
        state = "Offline"
    latest = data["rows"][0] if rows else []
    kind = latest[2] if len(latest) >= 3 else None
    frame = draw_birds(state, rows, battery,
                       "No bird or bat detections" if online else "Waiting for BirdWeather")
    draw_face(frame, kind, online, fresh, 0)
    from waveshare_epd.epd2in13_V3 import EPD
    panel = EPD()
    panel.init()
    try:
        panel.displayPartBaseImage(panel.getbuffer(frame))
        print(f"Base refresh complete: mascot={kind}, greeting={fresh} | {state} | {rows} | {battery}", flush=True)
        for index in range(1, 6):
            deadline = started + index * 30
            time.sleep(max(0, deadline - time.monotonic()))
            draw_face(frame, kind, online, fresh, index)
            panel.displayPartial(panel.getbuffer(frame))
            print(f"Partial face refresh {index} complete", flush=True)
    finally:
        panel.sleep()


if __name__ == "__main__":
    main()
