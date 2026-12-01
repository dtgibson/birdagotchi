import logging
import socket
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import faces


def battery_status():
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
    return f"Battery {voltage:.2f} V"


def draw_frame(host, uptime, battery):
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    label_font = ImageFont.truetype(font_path, 13)
    face_font = ImageFont.truetype(font_path, 44)
    image = Image.new("1", (250, 122), 255)
    draw = ImageDraw.Draw(image)
    draw.text((6, 4), host, font=label_font, fill=0)
    draw.line((5, 24, 244, 24), fill=0)
    expression = (faces.AWAKE, faces.HAPPY)[(uptime // 600) % 2]
    draw.text((125, 61), expression, anchor="mm", font=face_font, fill=0)
    draw.line((5, 97, 244, 97), fill=0)
    draw.text((6, 108), battery, anchor="lm", font=label_font, fill=0)
    draw.text((244, 108), f"Up {uptime // 3600}h {uptime // 60 % 60}m",
              anchor="rm", font=label_font, fill=0)
    return image


def main():
    try:
        battery = battery_status()
    except (OSError, ValueError) as error:
        logging.warning("PiSugar reading unavailable: %s", error)
        battery = "Battery unavailable"
    uptime = int(float(Path("/proc/uptime").read_text().split()[0]))
    frame = draw_frame(socket.gethostname(), uptime, battery)

    from waveshare_epd import epd2in13_V3
    display = epd2in13_V3.EPD()
    display.init()
    try:
        display.display(display.getbuffer(frame))
    finally:
        display.sleep()
    print(f"Display refresh complete. {battery}", flush=True)


if __name__ == "__main__":
    main()
