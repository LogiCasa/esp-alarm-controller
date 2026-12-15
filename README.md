<p align="center">
  <a href="https://www.logi.casa">
    <img src="assets/logo.png" alt="Logi.casa" width="320">
  </a>
</p>

<h1 align="center">ESP Alarm Controller</h1>

<p align="center">
  Open ESPHome firmware for the Logi.casa Alarm Controller:<br>
  64 zones, 8 extra inputs, 8 relay outputs, Ethernet, made for <a href="https://github.com/nielsfaber/alarmo">Alarmo</a> in Home Assistant.
</p>

---

## Contents

- [What is it?](#what-is-it)
- [Hardware at a glance](#hardware-at-a-glance)
- [Install the firmware](#install-the-firmware)
- [Quick start](#quick-start)
- [Set up Alarmo](#set-up-alarmo)
- [Wiring the inputs](#wiring-the-inputs)
- [Terminal overview](#terminal-overview)
- [Status LED](#status-led)
- [Updating the firmware](#updating-the-firmware)
- [Security](#security)
- [Troubleshooting](#troubleshooting)
- [Repository layout](#repository-layout)
- [License](#license)

---

## What is it?

The **Alarm Controller** brings the detectors of a wired alarm system (door and window contacts, motion detectors,
smoke detectors, tamper contacts) into [Home Assistant](https://www.home-assistant.io/), and lets Home Assistant switch
sirens and strobes. It runs [ESPHome](https://esphome.io/) on a WT32-ETH01 and connects over Ethernet.

The controller itself has **no alarm logic**. Everything (which zones are armed in which mode, entry and exit delays,
24-hour sensors, which sirens sound) is configured in Home Assistant with **Alarmo**. That keeps the controller simple
and puts all settings in one place.

## Hardware at a glance

| | |
|---|---|
| **Zones** | 64 opto-isolated inputs on 8 spring terminal blocks, for potential-free contacts |
| **Extra inputs** | 8 opto-isolated inputs on 2-pole connectors (for example tamper contacts) |
| **Outputs** | 8 relays with potential-free changeover contacts (sirens, strobes) |
| **Sensor power** | 5 fused 12 V groups with fault LED |
| **Power** | 12 VDC from a power supply with battery backup |
| **Network** | Ethernet (RJ45) |
| **Also** | Enclosure temperature sensor and fan output |
| **In Home Assistant** | `INPUT_01`–`72` and `RELAY_01`–`08`, numbered exactly as printed on the board |

---

## Install the firmware

Use the installer page: **<https://logicasa.github.io/esp-alarm-controller/>**

1. Open the enclosure and connect the alarm board to your computer with a data-capable micro-USB cable.
2. Put the **DIP switch in FLASH mode**.
3. Click **Install firmware** and choose the serial port. Use Chrome or Edge on a computer.
4. When it has finished, set the DIP switch back to **BOOT**.

> ⚠️ Always put the DIP switch back to BOOT. In FLASH mode the controller does not start after a power cut.

---

## Quick start

You need Home Assistant with the **ESPHome Device Builder** add-on (ESPHome 2026.9 or newer) and the **Alarmo** integration (via HACS).

1. **Connect and power the controller.** Plug in the network cable and apply 12 VDC. The status LED is red until Home Assistant connects.
2. **Open the ESPHome Device Builder.** The controller appears as a discovered device. Click **Take Control**.
3. **Let ESPHome install the firmware.** It creates a unique encryption key for your controller. You never have to type it.
4. In Home Assistant, go to **Settings → Devices & services**, find the controller and click **Add**. The status LED turns **blue**.

You now have these entities:

| Entity | Type | Meaning |
|---|---|---|
| `alarm_INPUT_01` … `alarm_INPUT_72` | binary sensor | The 72 inputs, numbered as on the board. **On = loop open** (door open, detector in alarm) |
| `alarm_RELAY_01` … `alarm_RELAY_08` | switch | The relay outputs, numbered as on the board |
| `Enclosure temperature` | sensor | Temperature inside the enclosure |
| `Enclosure fan`, `Fan automatic`, `Fan start temperature` | fan / config | The fan starts automatically at the set temperature and stops 5 °C lower |
| `ESP IP Address`, `ESP MAC Address`, `Uptime` | diagnostic | Network and status information |

---

## Set up Alarmo

1. **Name your inputs.** Open each `alarm_INPUT_xx` in Home Assistant and give it a clear name, such as *Front door* or *Motion living room*.
   Under **Show as**, choose the right type (door, window, motion, smoke, tamper). Alarmo uses this type to suggest sensible settings.
   You can keep the entity ID; renaming the entity ID breaks nothing in the controller.
2. **Add the sensors in Alarmo** (Alarmo → Sensors). Per sensor you choose the modes in which it is armed, whether it uses the entry delay,
   and whether it is always on (24 hours, for smoke and tamper).
3. **Choose the sirens** (Alarmo → Actions): switch on the `alarm_RELAY_xx` your siren or strobe is wired to when the alarm is triggered,
   and switch it off again when it is disarmed.
4. **Unused inputs** are always "open". Do not add them to Alarmo, or disable the entities in Home Assistant.

---

## Wiring the inputs

Each input is an optocoupler. It is **closed** when its input terminal is connected to the **+12 V terminal next to it**.

- **Normally closed (NC) contacts** (magnetic contacts, alarm relay of a motion detector, tamper switch): connect the contact between the
  input terminal and its +12 V terminal. At rest the loop is closed and the zone is *off*. When the contact opens, the zone turns *on*.
- **Detectors that need power** (motion detectors, 4-wire smoke detectors) get their 12 V from one of the fused sensor power connectors.
  Their alarm contact is wired as above.
- The relays are **potential-free**: they only switch. Feed your siren from the 12 V supply through the relay contact (COM to NO).

---

## Terminal overview

The entity numbers are the numbers printed on the board.

| Inputs | Where on the board | Connector |
|---|---|---|
| INPUT 01 – 08 | Top row, 1st block, numbered left to right | CN5 |
| INPUT 09 – 16 | Top row, 2nd block | CN16 |
| INPUT 17 – 24 | Top row, 3rd block | CN21 |
| INPUT 25 – 32 | Top row, 4th block | CN24 |
| INPUT 33 – 40 | Bottom row, 1st block | CN4 |
| INPUT 41 – 48 | Bottom row, 2nd block | CN15 |
| INPUT 49 – 56 | Bottom row, 3rd block | CN20 |
| INPUT 57 – 64 | Bottom row, 4th block | CN23 |
| INPUT 65 – 72 | 2-pole connectors on the left edge, top to bottom | CN2, CN3, CN7, CN8, CN9, CN11, CN12, CN14 |

Each input of a terminal block has its own +12 V terminal on the other level of the block.

RELAY 01 – 08 are numbered from left to right as printed on the board. Each relay connector is marked NC, COM, NO.

> INPUT 08, 16, 24, 32, 33, 41, 49, 57 and 65 use pin GPA7 or GPB7 of an MCP23017. The latest datasheet lists these pins as
> output-only. They work as inputs, but prefer them for less critical detectors.

---

## Status LED

| Colour | Meaning |
|---|---|
| 🔵 Blue | Connected to Home Assistant |
| 🔴 Red | Not connected to Home Assistant (starting up, network problem, or Home Assistant is restarting) |

Only Home Assistant counts. Other connections, such as the log viewer in ESPHome Builder, do not change the colour.

---

## Updating the firmware

Updates are installed from the **ESPHome Device Builder** in Home Assistant: open your controller and click **Install**.
Updates travel over the network and are protected by your controller's encryption key.

If a controller ever becomes unreachable, reflash it over **micro-USB** with the [installer page](#install-the-firmware).

After a restart or an update all relays are **off**, so a siren never starts by itself. The controller does not restart
when Home Assistant is away, so a siren that is sounding keeps sounding while Home Assistant restarts.

---

## Security

- **Home Assistant link:** after you take control, the connection is encrypted with a unique key per controller. Before that, a controller uses a public factory key that is the same for every unit, so take control right after installing.
- **Physical access matters:** anyone with access to the USB port can reflash the controller. Use the tamper inputs for the enclosure.
- **No shared secrets:** this repository contains no keys or passwords, and none should ever be committed to it.

---

## Troubleshooting

| Problem | What to check |
|---|---|
| The LED stays **red** | Check the network cable, and that Home Assistant is running and on the same network. |
| The controller does not start after a power cut | The DIP switch is still in FLASH mode. Set it to BOOT. |
| Home Assistant asks for an **encryption key** | Open the controller in the ESPHome Device Builder, choose *Show API key*, and paste it in. |
| An input is always **on** | The loop is open: check the wiring between the input terminal and its +12 V terminal. Unused inputs are always on. |
| An input is always **off** | The loop is permanently closed, or the contact is normally open (NO). Use an NC contact. |
| A detector has no power | Check the fault LED of its sensor power group. A lit LED means the resettable fuse tripped: look for a short circuit in that cable. |

---

## Repository layout

```
.
├── esp-alarm-ethernet.yaml        Ready-to-use config, Ethernet (generated)
├── src/
│   ├── common.yaml                Shared hardware and entities
│   └── network-ethernet.yaml      Ethernet specifics
├── site/                          The installer website
├── tools/                         Generators and checks
├── compat/                        Home Assistant entity names that must never change
├── example/customer-config.yaml   Example of a personal configuration
├── project.json                   Version, repository, ESPHome version
└── .github/workflows/             Build and publish
```

## Development

```
python tools/build_yaml.py        # regenerate esp-alarm-ethernet.yaml after editing src/
python tools/check_entities.py    # make sure no Home Assistant entity was renamed or removed
python tools/build_site.py        # regenerate site/index.html after editing site/index.template.html
```

Home Assistant builds entity IDs from the entity names, so renaming a zone or relay breaks users' Alarmo setup.
CI refuses such a change unless you deliberately accept it with `python tools/check_entities.py --update`.
See [RELEASING.md](RELEASING.md) for how to publish a new version.

---

## License

The code in this repository is released under the [MIT License](LICENSE). The Logi.casa name and logo are trademarks of Logi.casa and are not covered by that license.

## Support

Questions or problems? Contact us through the [Logi.casa support page](https://logi.casa/ticket/) or visit <https://www.logi.casa>.

<p align="center">
  <br>
  <a href="https://www.logi.casa"><img src="assets/logo.png" alt="Logi.casa" width="140"></a>
</p>
