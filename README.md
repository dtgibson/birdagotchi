# Birdagotchi

A pocket e-ink display for the three latest distinct birds and bats detected by a BirdWeather station of your choice. It runs on an original Raspberry Pi Zero W with 32-bit Raspberry Pi OS (Trixie), a 2.13-inch Waveshare V3 HAT (250 × 122, SKU 12915), and a PiSugar 2 1200 mAh battery.

![Birdagotchi preview with fictional detections](previews/birdweather-kawaii-display.png)

The Pi checks the station every three minutes. Between checks, the mascot changes pose every 30 seconds using partial refreshes. A newer detection triggers a one-minute greeting, even when the species is the same. If BirdWeather is unreachable, the screen shows cached sightings. The footer displays the measured battery voltage and a percentage estimated from PiSugar’s voltage curve.

## Restore the display

Start with network access on the Pi and a checkout of this repository. Run these commands on the Pi from the repository root.

```sh
sudo raspi-config nonint do_spi 0
sudo raspi-config nonint do_i2c 0
sudo apt update
sudo apt install python3-pil python3-smbus python3-spidev python3-gpiozero python3-lgpio fonts-dejavu-core
sudo reboot
```

Reconnect as the display user. Save the station ID outside the checkout. Timestamps default to UTC. To display local time, add a line such as `BIRDWEATHER_TIMEZONE=Europe/London` using the station’s IANA time zone.

```sh
install -d -m 700 ~/.config/birdagotchi
read -r -p "BirdWeather station ID: " station_id
(umask 077; printf 'BIRDWEATHER_STATION_ID=%s\n' "$station_id" > ~/.config/birdagotchi/station.env)
```

Return to the checkout and install the app and user units.

```sh
install -d ~/.local/share/piface/waveshare_epd ~/.config/systemd/user
install -m 644 app/*.py ~/.local/share/piface/
install -m 644 app/waveshare_epd/*.py ~/.local/share/piface/waveshare_epd/
install -m 644 systemd/piface.* ~/.config/systemd/user/
sudo loginctl enable-linger "$USER"
systemctl --user daemon-reload
systemctl --user enable --now piface.timer
```

Use a Raspberry Pi OS account with access to the `gpio`, `spi`, and `i2c` groups. Check the schedule and last refresh with the following commands.

```sh
systemctl --user list-timers piface.timer
cat "$XDG_RUNTIME_DIR/piface-refresh.log"
```

## Continue development

- **Station and battery** — `app/bird_station.py` fetches detections, caches the latest observations, reads the PiSugar sensor, and drives the refresh cycle. The user service reads the station ID and optional time zone from the local configuration file.
- **Screen and mascots** — `app/bird_screen.py` draws the layout and monochrome sprites. Run `PYTHONPATH=app python3 tools/render_poses.py > poses.png` on the Pi to preview all 16 poses without touching the panel. [Current pose sheet](previews/birdweather-kawaii-mascots.png)
- **Device setup** — `setup/provision` and `setup/secure-from-mac` are the optional helpers used for the hostname, key-only OpenSSH, Tailscale, and UFW. On a replacement Pi, enroll and test the administrator’s own SSH key first. Copy `setup/provision` to `~/.local/share/birdagotchi-setup/provision` on the Pi. The Mac helper uses the Tailscale macOS app and expects `BIRDAGOTCHI_LAN_HOST` (the Pi’s LAN IP), `BIRDAGOTCHI_HOST_KEY_ALIAS` (its previously verified SSH host name), and `BIRDAGOTCHI_SSH_KEY` (the local identity file path). It runs as `pi` and checks SSH over Tailscale before enabling the firewall.
- **Earlier artwork** — `legacy/` contains the original face-and-battery display. `previews/` includes the earlier artwork alongside the deployed kawaii version.

## Upstream sources

The two Waveshare driver files retain their original license notices and match commit `d28b3c4cfc78eef1c6cd6e6e3013654e449d2864`. [Waveshare e-Paper drivers](https://github.com/waveshareteam/e-Paper/tree/d28b3c4cfc78eef1c6cd6e6e3013654e449d2864/RaspberryPi_JetsonNano/python/lib/waveshare_epd)

The legacy face definitions and accompanying license come from Pwnagotchi commit `43fc990d2baa2b24e62fd1c43ef35877ab6ff11b`. [Upstream face definitions](https://github.com/jayofelony/pwnagotchi/blob/43fc990d2baa2b24e62fd1c43ef35877ab6ff11b/pwnagotchi/ui/faces.py)

BirdWeather supplies the station detections. PiSugar’s IP5209 reference implementation supplies the battery conversion and voltage curve. [BirdWeather](https://www.birdweather.com/) · [PiSugar IP5209](https://github.com/PiSugar/pisugar-power-manager-rs/blob/master/pisugar-core/src/ip5209.rs)
