#!/usr/bin/env python3
"""Minimal client for the Hitron CODA-4680-FIZ (Fizz) local web API.

Standard library only. Read-only by default. See fizz-modem-api.md for every endpoint.
Install: python -m pip install git+https://github.com/moarbetsy/fizz-hitron-coda-api
(or run this file directly: python fizz_modem_client.py ...)

    fizz-modem endpoints                  # list known read endpoints (no login)
    fizz-modem get /1/Device/CM/DsInfo    # one or more endpoints (prompts for the password)
    fizz-modem dump -o modem-dump.json    # every read-safe endpoint, secrets redacted
    fizz-modem dump --raw                 # ... without redaction (contains Wi-Fi keys!)
    fizz-modem help                       # pages that have a Help button (no login)
    fizz-modem help basic_ddns --lang fr  # that page's Help text, read from your modem

The password is read with getpass (or the FIZZ_PASSWORD environment variable) and never stored.
Writes are refused unless FizzModem(allow_writes=True); dangerous endpoints also need confirm=<path>.
Firmware verified: 7.3.5.1.2b21 (API 1.12.1). Writes were NOT tested against a live unit.
"""
from __future__ import annotations

__version__ = "0.1.0"

import argparse
import codecs
import getpass
import html
import http.cookiejar
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_HOST = "http://192.168.0.1"

# Read-safe GET endpoints. The flag says whether a logged-in GET returned errCode "000" (2026-12-04/05).
READ_ENDPOINTS: dict[str, tuple[str, bool]] = {
    "accesslogs": ("/1/Device/AccessLogs", True),
    "advanced_switch": ("/1/Device/Advanced/AdvancedSwitch", True),
    "cm_dsinfo": ("/1/Device/CM/DsInfo", True),
    "cm_dsofdm": ("/1/Device/CM/DsOfdm", True),
    "cm_sysinfo": ("/1/Device/CM/SysInfo", True),
    "cm_usinfo": ("/1/Device/CM/UsInfo", True),
    "cm_usofdm": ("/1/Device/CM/UsOfdm", True),
    "cm_version": ("/1/Device/CM/Version", True),
    "ddns": ("/1/Device/DDNS", True),
    "ddns_status": ("/1/Device/DDNS/Status", True),
    "dhcp_1": ("/1/Device/DHCP/1", True),
    "dhcp_lan": ("/1/Device/DHCP/Lan", True),
    "dhcp_reservation": ("/1/Device/DHCP/Reservation", True),
    "dhcp_wifi": ("/1/Device/DHCP/WIFI", True),
    "diagnostics_diaginfo": ("/1/Device/Diagnostics/DiagInfo", True),
    "dns": ("/1/Device/DNS", True),
    "firewall_devicefilter_rules": ("/1/Device/Firewall/DeviceFilter/Rules", True),
    "firewall_devicefilter_type": ("/1/Device/Firewall/DeviceFilter/Type", True),
    "firewall_inbound_rules": ("/1/Device/Firewall/Inbound/Rules", True),
    "firewall_inbound_status": ("/1/Device/Firewall/Inbound/Status", True),
    "firewall_keywordfilter_rules": ("/1/Device/Firewall/KeywordFilter/Rules", True),
    "firewall_keywordfilter_status": ("/1/Device/Firewall/KeywordFilter/Status", True),
    "firewall_keywordfilter_trustrules": ("/1/Device/Firewall/KeywordFilter/TrustRules", True),
    "firewall_level": ("/1/Device/Firewall/Level", True),
    "firewall_logs": ("/1/Device/Firewall/Logs", True),
    "firewall_servicefilter_rules": ("/1/Device/Firewall/ServiceFilter/Rules", True),
    "firewall_servicefilter_status": ("/1/Device/Firewall/ServiceFilter/Status", True),
    "firewall_servicefilter_trustrules": ("/1/Device/Firewall/ServiceFilter/TrustRules", True),
    "firewall_vpn": ("/1/Device/Firewall/VPN", True),
    "hosts": ("/1/Device/Hosts", True),
    "ippass": ("/1/Device/IpPass", True),
    "menu_battery": ("/1/Device/Menu/Battery", True),
    "menu_batterycharging": ("/1/Device/Menu/BatteryCharging", True),
    "menu_main": ("/1/Device/Menu/Main", True),
    "menu_sub": ("/1/Device/Menu/Sub", True),
    "moca": ("/1/Device/MoCA", True),
    "moca_node": ("/1/Device/MoCA/MocaNode", True),
    "mta_calllog_1": ("/1/Device/MTA/CallLog/1", True),
    "mta_calllog_2": ("/1/Device/MTA/CallLog/2", True),
    "mta_dhcpinfo": ("/1/Device/MTA/DhcpInfo", True),
    "mta_dynamicserviceflow": ("/1/Device/MTA/DynamicServiceFlow", True),
    "mta_serviceflow": ("/1/Device/MTA/ServiceFlow", True),
    "mta_statusinfo": ("/1/Device/MTA/StatusInfo", True),
    "router_capability": ("/1/Device/Router/Capability", True),
    "router_dmz": ("/1/Device/Router/DMZ", True),
    "router_location": ("/1/Device/Router/Location", True),
    "router_portforward": ("/1/Device/Router/PortForward", True),
    "router_portforward_all": ("/1/Device/Router/PortForward/all", True),
    "router_portforward_status": ("/1/Device/Router/PortForward/Status", True),
    "router_porttrigger": ("/1/Device/Router/PortTrigger", True),
    "router_porttrigger_all": ("/1/Device/Router/PortTrigger/all", True),
    "router_porttrigger_status": ("/1/Device/Router/PortTrigger/Status", True),
    "router_sysinfo": ("/1/Device/Router/SysInfo", True),
    "router_tr069": ("/1/Device/Router/TR069", True),
    "routing": ("/1/Device/Routing", True),
    "routing_staticrouter": ("/1/Device/Routing/staticRouter", True),
    "time": ("/1/Device/Time", True),
    "usb": ("/1/Device/USB", True),
    "usb_list": ("/1/Device/USB/List", True),
    "users_manage": ("/1/Device/Users/Manage", True),
    "users_name": ("/1/Device/Users/Name", True),
    "users_type": ("/1/Device/Users/Type", True),
    "wan": ("/1/Device/WAN", True),
    "wifi_accesscontrol": ("/1/Device/WiFi/AccessControl", True),
    "wifi_accesscontrol_status": ("/1/Device/WiFi/AccessControl/Status", True),
    "wifi_client": ("/1/Device/WiFi/Client", True),
    "wifi_client_1": ("/1/Device/WiFi/Client/1", True),
    "wifi_client_2": ("/1/Device/WiFi/Client/2", True),
    "wifi_client_ssids": ("/1/Device/WiFi/Client/SSIDs", True),
    "wifi_guestssid": ("/1/Device/WiFi/GuestSSID", True),
    "wifi_radios": ("/1/Device/WiFi/Radios", True),
    "wifi_radios_advanced": ("/1/Device/WiFi/Radios/Advanced", True),
    "wifi_radios_atf": ("/1/Device/WiFi/Radios/ATF", True),
    "wifi_radios_atfssid": ("/1/Device/WiFi/Radios/ATFSSID", True),
    "wifi_ssids": ("/1/Device/WiFi/SSIDs", True),
    "wifi_wps": ("/1/Device/WiFi/WPS", True),
}

# Writes that need FizzModem.write(..., confirm=<same path>) on top of allow_writes=True.
DANGEROUS: dict[str, str] = {
    "/1/Device/CM/Reboot": "reboots ({'reboot':'1'}) or FACTORY-RESETS ({'factoryReset':'1'}) the gateway",
    "/1/Device/Router/Backup/Restore": "overwrites the whole configuration (followed by a reboot)",
    "/1/Device/Router/Backup/Upload": "uploads a configuration file (step 1 of a restore)",
    "/1/Device/Router/Capability": "can switch to bridge mode (Wi-Fi off; Fizz: only a factory reset restores it)",
    "/1/Device/Users/Manage": "changes the admin password / idle timeout",
    "/1/Device/WiFi/Save": "applies Wi-Fi changes and can drop wireless clients",
    "/1/Device/IpPass": "IP passthrough: the target device loses access to the GUI",
    "/1/Device/USB/Eject": "unmounts the USB disk",
}

_SECRET_KEY = re.compile(r"pass|pswd|psk|key|token|secret|serial|sn$|mac|wpa|pin(code)?$|hostname|ssid|ip$|ipv6|gateway|dns"
                         r"|url$|location|configname",
                         re.I)
_SECRET_VAL = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b|\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[0-9a-fA-F]{1,4}(?::[0-9a-fA-F]{0,4}){2,7}\b")
_JS_ESCAPE_SAFE = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@*_+-./")


class ModemError(RuntimeError):
    pass


class SessionExpired(ModemError):
    pass


def js_escape(s: str) -> str:
    """Emulate the legacy JavaScript escape() the login page applies to username and password."""
    out = []
    for ch in s:
        cp = ord(ch)
        if ch in _JS_ESCAPE_SAFE:
            out.append(ch)
        elif cp < 256:
            out.append(f"%{cp:02X}")
        else:
            data = ch.encode("utf-16-be")
            for i in range(0, len(data), 2):
                out.append(f"%u{data[i]:02X}{data[i + 1]:02X}")
    return "".join(out)


def redact(obj, key: str = ""):
    """Mask values that identify the line or unlock the network (keys, MACs, IPs, serials, SSIDs)."""
    if isinstance(obj, dict):
        return {k: redact(v, k) for k, v in obj.items() if not k.startswith("\x00")}
    if isinstance(obj, list):
        return [redact(v, key) for v in obj]
    if isinstance(obj, str) and obj and key not in ("errCode", "errMsg"):
        if _SECRET_KEY.search(key):
            return "<redacted>"
        return _SECRET_VAL.sub("<redacted>", obj)
    return obj


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # surface 302 to the caller instead of following it
        return None


class FizzModem:
    def __init__(self, host: str = DEFAULT_HOST, allow_writes: bool = False, timeout: float = 15.0):
        self.host = host.rstrip("/")
        self.allow_writes = allow_writes
        self.timeout = timeout
        self.cookies = http.cookiejar.CookieJar()
        self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies), _NoRedirect())
        self.csrf: str | None = None

    # -- low level -------------------------------------------------------
    def _request(self, method: str, path: str, data: dict | None = None, headers: dict | None = None) -> str:
        url = self.host + path
        body = None
        hdrs = {"X-Requested-With": "XMLHttpRequest", "Accept": "application/json, text/javascript, */*; q=0.01"}
        hdrs.update(headers or {})
        if method == "GET":
            url += ("&" if "?" in url else "?") + "_=" + str(int(time.time() * 1000))
        else:
            body = urllib.parse.urlencode(data or {}).encode()
            hdrs["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
        try:
            with self._opener.open(req, timeout=self.timeout) as r:
                text = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307):
                raise SessionExpired(f"{path}: redirected to {e.headers.get('Location')} (not logged in)") from None
            raise ModemError(f"{path}: HTTP {e.code}") from None
        if "RedirectLoginIdentify" in text:
            raise SessionExpired(f"{path}: session expired")
        return text

    @staticmethod
    def _json(text: str, path: str):
        try:
            return json.loads(text)
        except ValueError:
            raise ModemError(f"{path}: non-JSON response ({text[:80]!r})") from None

    # -- session ---------------------------------------------------------
    def login(self, username: str, password: str) -> None:
        model = '{"username":"' + js_escape(username) + '", "password":"' + js_escape(password) + '"}'
        res = self._json(self._request("POST", "/1/Device/Users/Login", {"model": model}), "Users/Login")
        if res.get("result") != "success":
            raise ModemError(f"login failed: {res.get('result')}")  # e.g. Error_Password_Wrong
        self.refresh_csrf()

    def refresh_csrf(self) -> str:
        self.csrf = self.get("/1/Device/Users/CSRF").get("CSRF", "")
        return self.csrf

    def keepalive(self) -> None:
        """What the web UI does every 60 s. The idle limit is Users/Manage -> Users_list[0].idleTime (600 s)."""
        self._request("GET", "/1/Device/Users/Alive")

    def logout(self) -> None:
        try:
            self._request("POST", "/1/Device/Users/Logout")
        except ModemError:
            pass

    # -- API -------------------------------------------------------------
    def get(self, path: str):
        """GET a /1/Device/... endpoint and return parsed JSON. errCode '000' = OK, '001' = invalid params."""
        return self._json(self._request("GET", path), path)

    def write(self, path: str, model: dict, method: str | None = "PUT", confirm: str | None = None):
        """Backbone-style write: POST model=<JSON>&csrf=<token>[&_method=PUT|DELETE].

        Send the WHOLE object you got from the matching GET with your changes applied: the UI always does.
        method=None sends a 'create' (no _method), as the UI does for models without an 'id'.
        """
        if not self.allow_writes:
            raise PermissionError("writes are disabled; create FizzModem(allow_writes=True)")
        if path in DANGEROUS and confirm != path:
            raise PermissionError(f"{path} {DANGEROUS[path]}; pass confirm={path!r} to proceed")
        if not self.csrf:
            self.refresh_csrf()
        data = {"model": json.dumps(model, separators=(",", ":")), "csrf": self.csrf}
        headers = {}
        if method:
            data["_method"] = method
            headers["X-HTTP-Method-Override"] = method
        return self._json(self._request("POST", path, data, headers), path)

    def dump(self, include_unverified: bool = False) -> dict:
        out = {}
        for name, (path, verified) in READ_ENDPOINTS.items():
            if not verified and not include_unverified:
                continue
            try:
                out[path] = self.get(path)
            except SessionExpired:
                raise
            except ModemError as e:
                out[path] = {"_error": str(e)}
        return out

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.logout()


# -- Help text ----------------------------------------------------------------
# Every settings page has a Help dialog (#myModal) filled from lib/dict.js. Both files are
# served without login, so the text is read from your own modem rather than shipped here.
HELP_PAGES = [
    "basic_lan", "basic_capability", "basic_pf", "basic_pt", "basic_dmz", "basic_landns",
    "wireless_basic", "wireless_access", "wireless_advanced", "admin_management", "admin_diag",
    "admin_backup", "admin_timesetting", "admin_usb", "admin_devreboot", "admin_ippass",
    "security_firewall", "security_inbound", "security_servicefilter", "security_macfilter",
    "advanced_switch", "basic_ddns", "advanced_route", "advanced_location",
    # hidden on Fizz
    "advanced_docsis", "advanced_speedtest", "advanced_tr069", "basic_dns", "basic_moca", "basic_wan",
    "advanced_rip", "wireless_atf", "wireless_ipsetting", "admin_remote", "security_vpn",
    "security_keyword",
]
# Pages with Help strings in dict.js but no page template on this firmware.
_HELP_KEY_PREFIX = {"security_keyword": "Security_Keyword_Filter_Help_"}
_LANG_BLOCK = {"en": "lang_en_US", "fr": "lang_fr_CA"}


def _latin1_fallback(err: UnicodeDecodeError):
    return err.object[err.start:err.end].decode("latin-1"), err.end


codecs.register_error("fizz_latin1", _latin1_fallback)


def _fetch_static(host: str, path: str, timeout: float = 15.0) -> str:
    # dict.js is UTF-8 with a few stray Latin-1 bytes, so decode those as Latin-1.
    with urllib.request.urlopen(host.rstrip("/") + path, timeout=timeout) as r:
        return r.read().decode("utf-8-sig", "fizz_latin1")


def parse_dict_js(text: str, lang: str = "en") -> dict[str, str]:
    """Parse one language block of lib/dict.js ('"Key": "value",' per line)."""
    start = text.find(_LANG_BLOCK[lang])
    if start < 0:
        raise ModemError(f"language block {_LANG_BLOCK[lang]} not found in dict.js")
    end = min([i for i in (text.find("$.hitron.languages.", start + 1),) if i > 0] or [len(text)])
    out = {}
    for m in re.finditer(r'^\s*"([^"]+)"\s*:\s*"(.*)"\s*,?\s*$', text[start:end], re.M):
        raw = m.group(2)
        try:
            out[m.group(1)] = json.loads('"' + raw + '"')
        except ValueError:  # the French block has stray backslashes (class=\modal-body\)
            out[m.group(1)] = raw.replace('\\"', '"').replace("\\", "")
    return out


def html_to_text(s: str) -> str:
    s = re.sub(r"(?is)<button[^>]*(?:class=[\"']close|data-dismiss)[^>]*>.*?</button>", "", s)  # close (x)
    s = re.sub(r"(?is)<button[^>]*>(.*?)</button>", r"[\1]", s)  # buttons named in the text, e.g. [Reboot]
    s = re.sub(r"(?is)<h\d[^>]*>(.*?)</h\d>", lambda m: f"\n## {m.group(1).strip()}\n", s)
    s = re.sub(r"(?i)<li[^>]*>", "\n- ", s)
    s = re.sub(r"(?i)</t[dh]>\s*<t[dh][^>]*>", " | ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</div>", "\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    lines = [ln.strip() for ln in s.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def page_help(host: str, page: str, lang: str = "en", strings: dict | None = None) -> str:
    """Help dialog text of one page (template name, e.g. 'basic_ddns'), as plain text."""
    strings = strings or parse_dict_js(_fetch_static(host, "/webpages/lib/dict.js"), lang)
    if page in _HELP_KEY_PREFIX:
        order = {"Head": 0, "Body": 1, "Foot": 2}
        keys = sorted((k for k in strings if k.startswith(_HELP_KEY_PREFIX[page])),
                      key=lambda k: order.get(k.rsplit("_", 1)[-1], 3))
        return "\n\n".join(html_to_text(strings[k]) for k in keys)
    tpl = _fetch_static(host, f"/webpages/{page}.html")
    i = tpl.find('id="myModal"')
    if i < 0:
        return ""
    keys = re.findall(r'id="([A-Za-z0-9_]+)"', tpl[i:tpl.find("modal-footer", i)])
    try:  # some pages swap the Help body from their script (e.g. Diagnostics in bridge mode)
        keys += re.findall(r"[A-Za-z0-9]+_[A-Za-z0-9_]*_Help_[A-Za-z0-9_]+", _fetch_static(host, f"/webpages/js/{page}.js"))
    except (urllib.error.URLError, OSError):
        pass
    parts = [html_to_text(strings[k]) for k in dict.fromkeys(keys) if k in strings]
    return "\n\n".join(p for p in parts if p)


def main(argv=None) -> int:
    """Command-line entry point (installed as `fizz-modem`)."""
    if hasattr(sys.stdout, "reconfigure"):  # Windows: UTF-8 when redirected, never crash on a console
        if sys.stdout.isatty():
            sys.stdout.reconfigure(errors="replace")
        else:
            sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    ap.add_argument("--host", default=os.environ.get("FIZZ_HOST", DEFAULT_HOST))
    ap.add_argument("--user", default=os.environ.get("FIZZ_USER", "cusadmin"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("endpoints", help="list known read endpoints (no login)")
    g = sub.add_parser("get", help="GET one or more endpoints (paths or names from 'endpoints') in one login")
    g.add_argument("targets", nargs="+")
    g.add_argument("-o", "--output", help="write JSON here instead of stdout")
    g.add_argument("--raw", action="store_true", help="do not redact secrets")
    d = sub.add_parser("dump", help="GET every read-safe endpoint")
    d.add_argument("-o", "--output", help="write JSON here instead of stdout")
    d.add_argument("--raw", action="store_true", help="do not redact secrets (output then contains Wi-Fi keys)")
    d.add_argument("--all", action="store_true", help="also endpoints not verified live")
    h = sub.add_parser("help", help="print a page's Help text from your modem (no login)")
    h.add_argument("pages", nargs="*", help="template names, e.g. basic_ddns; 'all' for every page")
    h.add_argument("--lang", choices=sorted(_LANG_BLOCK), default="en")
    a = ap.parse_args(argv)

    if a.cmd == "endpoints":
        for name, (path, ok) in READ_ENDPOINTS.items():
            print(f"{name:36} {path}{'' if ok else '   (not verified live)'}")
        return 0

    if a.cmd == "help":
        if not a.pages:
            print("Pages with a Help button (use: help <page> | help all):")
            print("  " + "\n  ".join(HELP_PAGES))
            return 0
        strings = parse_dict_js(_fetch_static(a.host, "/webpages/lib/dict.js"), a.lang)
        for page in HELP_PAGES if a.pages == ["all"] else a.pages:
            text = page_help(a.host, page, a.lang, strings)
            print(f"===== {page} =====\n{text or '(no Help dialog on this page)'}\n")
        return 0

    pw = os.environ.get("FIZZ_PASSWORD") or getpass.getpass(f"Password for {a.user}@{a.host}: ")
    with FizzModem(a.host) as m:
        m.login(a.user, pw)
        del pw
        if a.cmd == "get":
            data = {}
            for target in a.targets:
                path = READ_ENDPOINTS.get(target, (target,))[0]
                try:
                    data[path] = m.get(path)
                except SessionExpired:
                    raise
                except ModemError as e:
                    data[path] = {"_error": str(e)}
            if len(data) == 1:
                data = next(iter(data.values()))
        else:
            data = m.dump(include_unverified=a.all)
        results = data if a.cmd == "dump" or len(a.targets) > 1 else {a.targets[0]: data}
        for path, body in results.items():
            status = body.get("_error") or f"errCode {body.get('errCode')}" if isinstance(body, dict) else "?"
            print(f"  {path}: {status}", file=sys.stderr)
        if not a.raw:
            data = redact(data)
        text = json.dumps(data, indent=2, ensure_ascii=False)
        if getattr(a, "output", None):
            with open(a.output, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"wrote {a.output}", file=sys.stderr)
        else:
            print(text)
    return 0


_cli = main  # backward-compatible name

if __name__ == "__main__":
    sys.exit(main())
