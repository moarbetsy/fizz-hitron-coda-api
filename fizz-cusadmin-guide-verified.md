# Fizz modem `cusadmin` guide — verified

**How this was checked (4 Dec 2026):**
1. **Live unit:** every menu was opened read-only on a Fizz **Hitron CODA-4680-FIZ** (hardware rev 2A, software **7.3.5.1.2b21**) in router mode. Nothing was changed.
2. **Web research:** Hitron CODA manuals and datasheets, Fizz FAQ text, app-store listings, and other ISPs' guides for the same hardware (TekSavvy, Rogers, NCF, Worldline).

Where the two disagree, the **live unit wins**: Hitron's older manuals and datasheets are out of date for current Fizz firmware. Facts that come only from research are tagged **(web)**. Facts about the **CODA-5610Q** (Fizz's Wi-Fi 6 model) were *not* checked on a live unit.

**Companion files**
- [Every page: fields, options, endpoints, and which pages have Help](fizz-cusadmin-pages-and-help.md). Covers all 28 Fizz menu pages, the login page and app shell, and 25 hidden pages.
- [Local web API reference](fizz-modem-api.md). 153 operations on 117 paths, 79 GETs verified live. Covers login, CSRF, request format, every field, and warnings.
- [OpenAPI 3 spec](fizz-modem-openapi.json) for Postman, Insomnia or code generators.
- [Python client](fizz_modem_client.py). Standard library only, read-only by default, redacts secrets, prints Help text.

---

## TL;DR: what the original guide got wrong

| Original claim | Reality |
|---|---|
| Five tabs | **Six**: Status · Basic · Wireless · Admin · Security · **Advanced** |
| Status has DOCSIS Provisioning / WAN / Event + MoCA | Only **Overview · System Information · Wireless**. DOCSIS pages are hidden on Fizz firmware (data still reachable, see §4). The CODA-4680/5610Q have no MoCA hardware **(web)** |
| Basic → MoCA | Not present |
| Firewall page = SPI toggle + UPnP + IPsec/PPTP | Firewall = **Firewall Level** presets + Ping-from-WAN. **UPnP → Basic → Gateway Function.** VPN → **Security → VPN Passthrough** (IPSec / PPTP / **L2TP**) |
| Security → "Service Filter" for chosen devices | Named **Port Blocking**. It blocks *outbound* ports on a schedule for **every** device except a Trusted PC list |
| Security → Keyword Filter | **Not in the Fizz menu.** The page is hidden, but its API (`/1/Device/Firewall/KeywordFilter/*`) still answers. See [API reference §2](fizz-modem-api.md#verified-live-facts) |
| Wi-Fi security "WPA2-PSK" | Choices: Open / WPA-Personal / **WPA3-Personal** / **WPA2-WPA3-Personal** (AES). There is no WPA2-only entry |
| Wireless → Advanced = Band Steering + WMM power-save | **Band Steering** + **802.11r** on both bands, plus **DFS** on 5 GHz. No WMM power-save |
| Disable band steering on the 2.4G tab | It appears on **both** the 2.4G and 5G tabs; disable it on both |
| Admin = Management / Diagnostics / Backup / Device Reset | Also **Time Setting**, **USB Storage**, **IP Passthrough** |
| Password = current Wi-Fi password, or `password` | The Wi-Fi password chosen **at first setup** becomes the admin password **once**. Later Wi-Fi changes don't change it **(web)** |
| Changing Wi-Fi password in the app "syncs" with cusadmin | **No evidence**, and Hitron/Rogers docs say the opposite. The current Fizz Wi-Fi app logs in with your **Fizz account**, not cusadmin **(web)** |
| In bridge mode, manage at 192.168.100.1 | Generic Hitron behaviour, **unconfirmed on Fizz**. Fizz's documented way back from bridge mode is a **factory reset (hold reset 10 s)** **(web)** |
| Plug your router into LAN Port 1 | Fizz's FAQ says **any of the four numbered ports**. Port 1 is a safe habit **(web)** |
| "Yellow LAN ports" | The yellow/green are link-speed **LEDs**, not port colours **(web)** |
| "cusadmin = Customer Administrator" | An informal guess; neither Fizz nor Hitron spells it out **(web)** |

Things the guide got **right**: 192.168.0.1, username `cusadmin`, DHCP reservations in LAN Setup, the bridge-mode toggle location, Port Forwarding / Triggering / DMZ, custom DNS via the DNS page, the Wi-Fi Site Survey under Admin → Diagnostics, Guest and WPS sub-tabs, MAC access control, and Device Filter schedules.

---

## 1. Logging in

| | |
|---|---|
| URL | `http://192.168.0.1` (login page `/webpages/login.html`). Reach it over Fizz Wi-Fi or an Ethernet cable in any LAN port |
| Username | `cusadmin` (case-sensitive; the Management page does not let you rename it) |
| Password | The Wi-Fi password you set during the **first setup (EasyConnect)**, unless you've since changed it in Admin → Management. The factory default `password` only applies before first setup. Forgotten? Fizz's answer is a factory reset **(web)** |
| Language | **English / Français** selector on the login page and in the top bar |
| Session timeout | Admin → Management → **Idle Time** (1 min – 2 h, default 10 min) |
| Remember me | **Avoid it on shared computers.** It leaves browser cookies named `userName` and `password` that page scripts can read (they are not HttpOnly) |

The login page header shows the exact model (e.g. "CODA-4680-FIZ Login").

**Security tip:** if your admin password is still the Wi-Fi key from first setup, anyone on your Wi-Fi can log in as cusadmin. Change it under Admin → Management.

**Fizz officially documents cusadmin.** Its FAQs send customers to 192.168.0.1 as cusadmin for setup, bridge mode and band steering **(web)**. What cusadmin **can't** do is change firmware: Fizz pushes firmware remotely (TR-069/TR-369 management), and some Hitron pages (DOCSIS, MoCA, Keyword Filter, Remote Management) are hidden in Fizz's build. Most of their APIs still answer a logged-in session (§6).

---

## 2. The real menu map (CODA-4680-FIZ, firmware 7.3.5.1)

### Status (read-only)
| Sub-page | What it shows |
|---|---|
| **Overview** | Model, software version, serial, system time, LAN/WAN uptime, **WAN IPv4 + IPv6**, WAN DNS servers, Wi-Fi summary per band (security mode, **Wi-Fi key in clear text**), Port Blocking and Device Filter summaries. *No connected-device list.* |
| **System Information** | Model, software version, serial, HFC (cable) MAC, time zone, WAN/LAN IP, WAN/LAN traffic counters since boot |
| **Wireless** | Per-band radio status, mode, current channel; SSID overview (broadcast, WMM, security); Guest SSID status; wireless clients |

### Basic
| Sub-page | Options |
|---|---|
| **LAN Setup** | Private LAN IP (default `192.168.0.1`), subnet, LAN DHCP on/off, **DHCP Reservation** pop-up (pick from the DHCP client table or add name + IP + MAC), lease time (30 min → Forever, default 1 day), DHCP start/end (default `.10`–`.200`), **Connected Devices** list |
| **Gateway Function** | **Residential Gateway Function** Enabled/Disabled (Disabled = bridge mode) · **DOCSIS or LANasWAN** (DOCSIS / LANasWAN / Auto Select) · **DOCSIS Router Mode** (IPv4 / IPv6 / **Dual**, default Dual) · **UPnP** · **SIP ALG** (off by default) |
| **Port Forwarding** | Master switch **"All Port Forwarding Rules"** must be Enabled first. **Add Rule**: common-app presets, name, protocol (**TCP, UDP, TCP/UDP, GRE, ESP**), public port range, private port range, local IP, optional **remote-IP restriction** |
| **Port Triggering** | Master switch, then rules: trigger range, target range, protocol, **timeout (ms)**, **two-way** |
| **DMZ** | Enable DMZ + one DMZ host IP (connected-devices picker) |
| **DNS** | **DNS Obtain: Auto / Manual** · **DNS Proxy: Enabled / Disabled** (Enabled by default, so clients use `192.168.0.1` as DNS) · **Domain Suffix** (default `ht.home`) · two proxy host names |

### Wireless
| Sub-page | Options |
|---|---|
| **Basic Settings → 2.4G** | Radio ON/OFF · mode (b / g / n / g/n / **b/g/n**) · bandwidth **20 or 20/40 MHz** · channel **Auto or 1–11** · WPS on/off · SSID name, enable, **broadcast (hide)**, **WMM(QoS)** · security mode · password |
| **Basic Settings → 5G** | Radio ON/OFF · mode (a / n / a/n / ac / **a/n/ac**) · bandwidth **20 / 40 / 80 MHz** · channel **Auto, 36-40-44-48, or 149-153-157-161** · same SSID/security fields |
| **Basic Settings → WPS** | **PBC** (push button) or **PIN** |
| **Basic Settings → Guest** | Enable guest network · **separate guest SSID for 2.4 and 5 GHz** · one shared guest password |
| **Access Control** | Wireless Client Filter: **Allow All / Allow Listed / Block Listed** (one global mode) + managed devices by MAC |
| **Advanced → 2.4G** | **Band Steering** · **Support 802.11r** (fast roaming) |
| **Advanced → 5G** | **Band Steering** · **DFS** · **Support 802.11r** |

- **Security modes:** Open, WPA-Personal, **WPA3-Personal**, **WPA2-WPA3-Personal** (AES only). Hitron's 4680 datasheet says "no WPA3" **(web)**; current Fizz firmware does offer it.
- **Radio generation:** the CODA-4680 is **Wi-Fi 5** (802.11n at 2.4 GHz, 802.11ac at 5 GHz, max 80 MHz). The **CODA-5610Q** is Fizz's **Wi-Fi 6** model **(web)**.
- **Band steering default:** Fizz says it's **on by default**. When on, both bands broadcast as one network **(web)**.

### Admin
| Sub-page | Options |
|---|---|
| **Management** | Username (fixed), old/new/confirm password, **Idle Time** |
| **Diagnostics** | **Wi-Fi Site Survey** (nearby networks: channel, SSID, BSSID, security, signal %, mode, WPS) · **Ping** · **Traceroute** |
| **Backup** | **Backup** (downloads an *encrypted* config file) · **Restore** (CRC-checked; modem reboots after) |
| **Time Setting** | SNTP on/off, time zone, NTP server, automatic DST |
| **USB Storage** | SMB/Samba sharing of a USB drive on the LAN (FAT16/FAT32/NTFS). Some ISPs' 4680 builds don't support the USB port, and this wasn't tested on Fizz **(web)** |
| **Device Reset** | **Reboot** · **Factory Reset** |
| **IP Passthrough** | ON/OFF; mode **Port** (LAN 1–4) or **MAC**. Hands the public IP to one device or port while the modem keeps routing and Wi-Fi for everyone else. Per Hitron's guide, the passthrough device can't reach the modem's GUI, and undoing it may need a factory reset **(web)** |

### Security
| Sub-page | Options |
|---|---|
| **Firewall** | **Firewall Level**: Maximum (blocks P2P and voice apps; allows web, email, VPN, DNS, iTunes) / Typical (blocks P2P) / **Minimum (default; only IDENT 113 blocked, IDS on)** / Custom (tick services to block; Hitron docs say Custom also exposes an "Entire Firewall" on/off **(web)**, not checked live) · **Ping From WAN** Allow/Deny |
| **IPv6 Inbound** | IPv6 firewall Enabled/Disabled · IPv6 WAN ping Allow/Deny · inbound IPv6 rules (port range, protocol, local IP/CIDR, remote IP/CIDR) |
| **Port Blocking** | Blocks **outbound** traffic to chosen ports/protocols, with optional **weekdays + time** schedule. Applies to all devices except the **Trusted PC List** |
| **Device Filter** | **Allow All / Allow Listed / Block Listed** for LAN devices by MAC, each with **managed weekdays + time** (the "bedtime" feature) |
| **VPN Passthrough** | **IPSec**, **PPTP**, **L2TP**, each Enabled/Disabled |

### Advanced
| Sub-page | Options |
|---|---|
| **Switch Setup** | 4 LAN ports: link status; speed/duplex (Auto, 1 Gbps, 100/10 Mbps full/half); per-port ON/OFF |
| **DDNS** | Dynamic DNS client: DynDNS, FreeDNS (afraid.org), ZoneEdit, easyDNS, TZO, 3322, Sitelutions, DNS-O-Matic, Hurricane Electric, DynSIP, **Dynu**, **DuckDNS**; force-update interval |
| **Static Route** | Name, destination, gateway |
| **Device Location** | Text label for the modem's location (used to optimise Fizz Wi-Fi extenders) |

---

## 3. Fizz-specific facts (web)

- **Models:** **CODA-4680** (Wi-Fi 5) on most plans; **CODA-5610Q** (Wi-Fi 6, a 2.5G port + 1G ports) on Fizz's biggest plans. Existing customers who upgrade may keep their 4680. Fizz doesn't allow customer-owned modems, but your own router behind the modem is fine.
- **Apps:** **"My Fizz"** (account) and **"Fizz Wi-Fi"** (network). Fizz Wi-Fi is a Hitron cloud app (`com.hitrontech.cloud.fizz.wifi`) that requires a Hitron CODA modem. You sign in with your **Fizz account**. It can list devices, pause or block them, set bedtime schedules, reset or share the Wi-Fi password, create a guest network, run speed tests, add extenders, and toggle band steering. It **can't** do port forwarding, DNS, IP reservations or bridge mode.
- **Bridge mode, per Fizz's FAQ:** both Wi-Fi radios turn off. To get Wi-Fi back, **factory-reset** (hold reset 10 s), which wipes everything. The Fizz Wi-Fi app has nothing left to manage in bridge mode.
- **Public IP / IPv6 (live unit):** the WAN had a **public IPv4 (not CGNAT)** and a **global IPv6** address, with Router Mode set to Dual. Researchers found no Fizz documentation either way, and nocgnat.ca lists Fizz as "unknown".
- **Blocked ports (web, unverified for Fizz):** Vidéotron residential reportedly blocks inbound **25** and **80** (plus 23, 110, 1194). Fizz runs on Vidéotron's network, so a web server on :80 may not be reachable.
- **Cloud overwriting local changes:** plausible (Fizz manages the modem via TR-069 and the cloud app), but **no report confirms it**. Treat "don't edit Wi-Fi in both places at once" as a precaution, not a known bug.

---

## 4. Hidden cable-signal (DOCSIS) data

Fizz hides the DOCSIS menu pages, but the modem still returns the data as JSON to a logged-in browser. These are read-only addresses, verified on the live unit:

| URL (open while logged in) | Contents |
|---|---|
| `http://192.168.0.1/1/Device/CM/DsInfo` | Downstream SC-QAM channels: frequency, modulation, **power (dBmV)**, **SNR (dB)**, corrected/uncorrectable codewords |
| `http://192.168.0.1/1/Device/CM/UsInfo` | Upstream channels: frequency, modulation, **power**, bandwidth |
| `http://192.168.0.1/1/Device/CM/DsOfdm` | DOCSIS 3.1 downstream OFDM (lock status, PLC power, occupied bandwidth) |
| `http://192.168.0.1/1/Device/CM/UsOfdm` | DOCSIS 3.1 upstream OFDMA |
| `http://192.168.0.1/1/Device/CM/SysInfo` | Cable-side provisioning (network access, provisioned rates) |

Typical healthy ranges: downstream power about **−7 to +7 dBmV**, downstream SNR **≥ 33 dB** (256-QAM), upstream power about **35–50 dBmV**. A steadily climbing **uncorrectable** count points to line noise, so call Fizz.

---

## 5. Common tweaks, corrected

| Goal | Correct path | Notes |
|---|---|---|
| **Own router (bridge mode)** | Admin → **Backup** first. Then Basic → Gateway Function → Residential Gateway Function = **Disabled** → Save Changes (the modem restarts itself) | Connect your router to a numbered LAN port (port 1 is the safe habit). Hitron guides suggest unplugging other LAN devices first so the right device gets the public IP. **To undo:** factory reset (10 s), per Fizz. 192.168.100.1 *may* reach the modem, but this is unconfirmed on Fizz |
| **Public IP to one device, no full bridge** | Admin → **IP Passthrough** → ON → Port (LAN 1–4) or MAC | Keeps Fizz Wi-Fi and the app working for everything else. Not tested live; the device loses access to the modem GUI **(web)** |
| **Split 2.4 / 5 GHz** | Wireless → Advanced → **2.4G** tab: Band Steering = Disabled → Save; **5G** tab: Band Steering = Disabled → Save. Then Wireless → Basic Settings → 2.4G / 5G: give each SSID its own name | Fizz's app can also toggle band steering **(web)** |
| **Crowded Wi-Fi** | Admin → Diagnostics → **Wi-Fi Site Survey**, then Wireless → Basic Settings | 2.4 GHz: channel **1, 6 or 11** at **20 MHz**. 5 GHz: pick the emptier block (36–48 vs 149–161). **DFS** (Advanced → 5G) can open more channels, at the cost of possible radar-triggered channel changes |
| **Open ports** | Basic → LAN Setup → **DHCP Reservation** → Basic → Port Forwarding → **All Port Forwarding Rules = Enabled** → **Add Rule** | Check that the WAN IP on Status → Overview matches an external "what is my IP" (a mismatch or a 100.64.x.x address means CGNAT). For IPv6, add rules under **Security → IPv6 Inbound**. Try **UPnP** (Gateway Function) before resorting to the DMZ |
| **Custom DNS (e.g. 1.1.1.1)** | Basic → DNS → DNS Obtain = **Manual** → enter servers → Save; then renew each device's DHCP lease | Hitron's help says the proxy forwards to your manual servers. Rogers users with the same firmware report clients only *see* them with **DNS Proxy = Disabled**, so check with `ipconfig /all`. IPv6 clients may still get Fizz's IPv6 DNS **(web)**. Setting DNS per device always works |
| **Bedtime for a device** | Security → **Device Filter** → Block Listed → Add Managed Device (MAC, weekdays, time) | Or use the Fizz Wi-Fi app's bedtime schedules |

---

## 6. Help buttons, hidden pages and the API

**Help.** Most setting pages have a **Help** button that opens a "… Setting Guide" dialog. The text lives in `/webpages/lib/dict.js` (English and French). That text is Hitron's, so it isn't copied into this repo. Print any page's Help from your own modem, no login needed: `python fizz_modem_client.py help basic_ddns` (or `help all`, add `--lang fr` for French). [fizz-cusadmin-pages-and-help.md](fizz-cusadmin-pages-and-help.md) says which pages have one. These pages have no Help button:
- the three Status pages;
- **VPN Passthrough** (its button is commented out in the page template);
- the hidden DOCSIS, MoCA, MTA and log pages.

**API.** The web UI is a thin JavaScript client over a JSON API at `http://192.168.0.1/1/Device/…`:
1. Log in with `POST /1/Device/Users/Login`. You get a `PHPSESSID` session cookie.
2. Fetch a CSRF token with `GET /1/Device/Users/CSRF`.
3. Read with GET.
4. Write with POST using form fields `model=<JSON>&csrf=<token>&_method=PUT`.

Every `/1/Device` address, `CM/Version` included, redirects to the login page until you log in. The full reference is [fizz-modem-api.md](fizz-modem-api.md).

**Hidden pages whose API still answers** (tested live with read-only GETs, errCode `000`):

| Hidden feature | Endpoints | What the live unit returns |
|---|---|---|
| DOCSIS signal | `CM/DsInfo`, `CM/UsInfo`, `CM/DsOfdm`, `CM/UsOfdm`, `CM/SysInfo` | Real channel data (§4) |
| Keyword Filter | `Firewall/KeywordFilter/Status`, `/Rules`, `/TrustRules` | `kwdfilter: OFF`, empty lists |
| MoCA | `MoCA`, `MoCA/MocaNode` | `moca_status: OFF`, empty fields (no MoCA hardware) |
| Phone (MTA) | `MTA/StatusInfo`, `MTA/DhcpInfo`, `MTA/ServiceFlow`, `MTA/DynamicServiceFlow`, `MTA/CallLog/1` and `/2` | Lines "Not configured" (no Fizz phone service) |
| RIP routing | `Routing` | Per-interface RIP settings (`enableAll: false`) |
| Airtime Fairness | `WiFi/Radios/ATF`, `WiFi/Radios/ATFSSID` | `atfEnable: Disabled` on both bands |
| WAN / TR-069 | `WAN`, `Router/TR069` | WAN IPv4/IPv6 address, gateway and DNS (DHCP); the ISP's TR-069 management server URL |
| Logs | `AccessLogs`, `Firewall/Logs` | GUI login history (user, time, source IP); firewall events |

Writes to these endpoints were **not** tested. Changing hidden settings that Fizz manages remotely (TR-069, WAN, RIP) can break service, and Fizz may overwrite them.

---

## Sources

Live unit: Hitron CODA-4680-FIZ (rev 2A), firmware 7.3.5.1.2b21, read on 2026-12-04, including the on-page Help text for each screen.

Web (collected 2026-12-04; fizz.ca itself blocked automated fetches, so Fizz FAQ text was read through search snippets of a staging copy and through user quotes):
- Fizz FAQ: "How can I use my own Wi-Fi router with Fizz?" (staging copy): https://cmsdev.etiya.com/en/faq/how-can-i-use-my-own-wi-fi-router-fizz
- Fizz FAQ: "What are the Wi-Fi technologies used at Fizz?" (staging copy): https://cmsdev.etiya.com/faq/what-are-wi-fi-technologies-used-fizz
- Fizz FAQ: "How do I set up my Wi-Fi modem?" (staging copy): https://cmsdev.etiya.com/en/faq/how-install-my-wi-fi-modem
- Fizz Wi-Fi app, App Store: https://apps.apple.com/ca/app/fizz-wi-fi/id6467438244
- Fizz developer page (My Fizz + Fizz Wi-Fi): https://apps.apple.com/ca/developer/id1449022169
- Fizz users on CODA-4680 bridge mode (Fongo forum, Dec 2024): https://forum.fongo.com/viewtopic.php?t=20844
- Hitron CODA-4x8x User's Guide v1.0 (2016): https://lightspeed.ca/wp-content/uploads/2021/09/Internet-Lightspeed-Hitron-CODA-4680.pdf
- Hitron CODA-551x User's Guide v1.1 (2020): https://kbot-mcc.adrentech.com/assets/documents/modem%20user%20guides/Hitron_CODA-551x_User_Guide.pdf
- Hitron CODA-4x8x Quick Install Guide: https://us.hitrontech.com/wp-content/uploads/2020/07/0440010285N0_CODA-4X8X_QIG_Ver.2A_1222.pdf
- Hitron CODA-4680 datasheet: https://speedguide.net/images/hardware/hitron/coda4680_ds.pdf
- Hitron CODA5610Q product page: https://us.hitrontech.com/products/service-providers/coda-5610-cable-modem-router/
- TekSavvy: CODA-4680 / CODA-5610Q: https://help.teksavvy.com/knowledge-base/all-about-the-hitron-coda-4680/ · https://help.teksavvy.com/knowledge-base/all-about-the-hitron-coda-5610q/
- NCF HelpWiki, CODA-4680: https://help.ncf.ca/Hitron_CODA-4680
- Rogers, CODA admin password: https://www.rogers.com/support/internet/how-to-sign-into-and-change-the-password-of-your-hitron-coda-modem
- Worldline, Hitron bridge mode: https://help.worldline.ca/en/article/how-do-i-put-my-hitron-cable-modem-into-bridge-mode-1hw8g5v/
- nocgnat.ca (Canadian ISP CGNAT/port table): https://nocgnat.ca/
