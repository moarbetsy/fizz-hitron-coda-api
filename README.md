# fizz-hitron-coda-api

Unofficial documentation and a small Python client for the **local web API** of the **Hitron CODA-4680** gateway that Fizz (Canada) supplies.

The modem's admin page at `http://192.168.0.1` (user `cusadmin`) is a JavaScript app on top of a JSON API. This repo documents that API endpoint by endpoint, maps every admin page to the calls it makes, and gives you a read-only client that works with nothing but Python's standard library.

> Not affiliated with Fizz, Vidéotron or Hitron Technologies. Use at your own risk.

## What's in it

| File | What it is |
|---|---|
| [`fizz-cusadmin-guide-verified.md`](fizz-cusadmin-guide-verified.md) | Plain-language guide to the `cusadmin` interface: the real menu map, Fizz-specific facts, common tweaks (bridge mode, splitting 2.4/5 GHz, port forwarding, DNS), and hidden DOCSIS signal data. |
| [`fizz-modem-api.md`](fizz-modem-api.md) | Full API reference: login, CSRF token, request encoding, error codes, and **153 operations on 117 paths** with request and response fields. |
| [`fizz-modem-openapi.json`](fizz-modem-openapi.json) | The same API as an OpenAPI 3.0 spec for Postman, Insomnia or code generators. |
| [`fizz-cusadmin-pages-and-help.md`](fizz-cusadmin-pages-and-help.md) | Every admin page (28 on Fizz's menu, 25 hidden): fields, options, validation rules, the API key behind each field, and the endpoints it calls. |
| [`fizz_modem_client.py`](fizz_modem_client.py) | Python client: log in, read any endpoint, dump everything with secrets redacted, print a page's Help text. |

## Quick start

You need Python 3.8 or newer, and a computer connected to the modem by Wi-Fi or Ethernet.

```sh
python fizz_modem_client.py endpoints              # list the read endpoints (no login)
python fizz_modem_client.py get cm_dsinfo          # one endpoint, by name...
python fizz_modem_client.py get /1/Device/CM/Version wifi_radios   # ...or by path; several per login
python fizz_modem_client.py dump -o modem.json     # every read endpoint, secrets redacted
python fizz_modem_client.py help basic_ddns        # a page's Help text, read from your modem
python fizz_modem_client.py help all --lang fr     # every Help dialog, in French
```

The client asks for the `cusadmin` password at a hidden prompt and never stores it. Set `FIZZ_PASSWORD` to skip the prompt in scripts, and `--host` (or `FIZZ_HOST`) if your modem isn't at `192.168.0.1`.

From Python:

```python
from fizz_modem_client import FizzModem

with FizzModem() as modem:              # logs out when the block ends
    modem.login("cusadmin", password)
    downstream = modem.get("/1/Device/CM/DsInfo")["Freq_List"]
```

## How the API works

```text
POST /1/Device/Users/Login    model={"username":"cusadmin","password":"..."}   -> {"result":"success"} + PHPSESSID cookie
GET  /1/Device/Users/CSRF     -> {"CSRF":"<token>"}
GET  /1/Device/<Resource>     -> {"errCode":"000","errMsg":"", ...}
POST /1/Device/<Resource>     model=<whole object as JSON>&csrf=<token>&_method=PUT
POST /1/Device/Users/Logout
```

- Requests are form-encoded. Writes send the **whole object** from the matching GET, with your changes applied.
- Every `/1/Device/*` address redirects to the login page until you log in, `CM/Version` included. Static files under `/webpages/` are public.
- `errCode` `"000"` means OK. `"001"` (`Invalid Paramters.`, sic) means the address only accepts writes.
- Pages that Fizz hides from the menu still have working APIs: DOCSIS signal levels, Keyword Filter, MoCA, phone line (MTA), RIP, Airtime Fairness, WAN, TR-069 and logs.

The details are in [`fizz-modem-api.md`](fizz-modem-api.md).

## What has been tested

| | Status |
|---|---|
| Login, session cookie, CSRF token, logout | ✅ Tested on a live modem |
| All 76 read endpoints in the client (79 GET operations in the docs) | ✅ Every one returned `errCode 000` on a live modem, with the documented fields |
| `help` command, English and French, 36 pages | ✅ Tested on a live modem |
| **Writes** (saving settings, reboot, reset, restore) | ❌ **Not tested.** Formats come from the web interface's own code |

Tested on a Fizz **CODA-4680-FIZ**, hardware 2A, firmware **7.3.5.1.2b21** (API `1.12.1`), in December 2026. The CODA-5610Q and other firmware versions are likely similar but untested.

## Safety

- **The client is read-only by default.** `write()` refuses unless you create `FizzModem(allow_writes=True)`.
- Endpoints that can cut you off also need `confirm=<path>`: reboot, factory reset, config restore, bridge mode, admin password, Wi-Fi apply and IP passthrough.
- `POST /1/Device/CM/Reboot` reboots **or factory-resets** the modem, depending on the body.
- Bridge mode turns Wi-Fi off. Fizz's documented way back is a factory reset.
- Fizz manages the modem remotely (TR-069) and may overwrite settings you change through hidden endpoints.

## Privacy

- `dump` and `get` hide Wi-Fi keys, passwords, MAC and IP addresses, serial numbers, SSIDs, host names and similar fields. `--raw` turns that off, so **never share a raw dump**.
- The login page's **Remember me** option stores your username and password in cookies that page scripts can read. Don't use it on a shared computer.
- If your admin password is still the Wi-Fi key from first setup, anyone on your Wi-Fi can log in. Change it under Admin → Management.

## Help text

Most admin pages have a **Help** button. That text belongs to Hitron, so it isn't copied here. `python fizz_modem_client.py help <page>` prints it from your own modem, which serves it without a login. Run `help` with no page name to list the pages.

## How this was made

The documentation comes from reading the scripts and templates that the modem itself serves to your browser, then checking every read endpoint against a live unit with read-only requests. No firmware was extracted or modified. Live examples in the docs are redacted.

Corrections are welcome, especially results from other firmware versions, the CODA-5610Q, or tested writes. Please open an issue or a pull request, and redact your own data first.

## License

[MIT](LICENSE). Hitron, CODA and Fizz are trademarks of their respective owners.
