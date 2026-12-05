# Hitron CODA-4680-FIZ (Fizz) — local web API reference

**Device:** Hitron CODA-4680-FIZ, hardware 2A, firmware 7.3.5.1.2b21, API version reported `1.12.1`, web type `CODA-4582-RES`.  
**Built 2026-12-04/05 from:** (1) static analysis of every page script and template the modem serves under `/webpages/` (54 pages, including ones Fizz hides from the menu); (2) a live, logged-in, **read-only** GET of every read endpoint (values redacted); (3) unauthenticated probes.  
**Not tested live:** any write (POST). Write formats come from the UI code; treat them as accurate-but-unverified.

> ⚠️ Writes change a live gateway. `/1/Device/CM/Reboot` reboots **or factory-resets** depending on the body. `/1/Device/Router/Capability` can switch to bridge mode (Fizz: only a factory reset restores Wi-Fi). Read the per-endpoint notes first.

Companion files: [OpenAPI 3 spec](fizz-modem-openapi.json) · [Pages & fields](fizz-cusadmin-pages-and-help.md) · [Python client](fizz_modem_client.py)

## Contents
1. [Quick start](#quick-start)  2. [Verified live facts](#verified-live-facts)  3. [Transport, auth, session (from UI code)](#transport-auth-session)  4. [Endpoint index](#endpoint-index)  5. [Endpoint details](#endpoint-details)  6. [Open questions](#open-questions)

<a id="quick-start"></a>
## 1. Quick start
```text
1. POST /1/Device/Users/Login              Content-Type: application/x-www-form-urlencoded
   model={"username":"cusadmin","password":"<pw>"}        (no csrf; strings JS-escape()d)
   -> {"result":"success"}  + Set-Cookie: PHPSESSID=...; HttpOnly
2. GET  /1/Device/Users/CSRF?_=<ts>        -> {"CSRF":"<token>"}
3. GET  /1/Device/<Resource>?_=<ts>        -> {"errCode":"000","errMsg":"", ...}
4. POST /1/Device/<Resource>               model=<JSON of the WHOLE object>&csrf=<token>&_method=PUT
   header X-HTTP-Method-Override: PUT, X-Requested-With: XMLHttpRequest
5. POST /1/Device/Users/Logout             (empty body)
Not logged in / expired  -> HTTP 302 Location: /webpages/login.html  (or a 200 HTML body containing "RedirectLoginIdentify")
```

<a id="verified-live-facts"></a>
## 2. Verified live facts (override the code-only notes below)
- **All** `/1/Device/*` endpoints (including `CM/Version`, `Users/CSRF`, `Users/Alive`, `Menu/Main`) return **HTTP 302 → `/webpages/login.html`** without an authenticated session. Static files under `/webpages/` (HTML, JS, `lib/dict.js`) are public.
- Session cookie: **`PHPSESSID`** (`path=/; HttpOnly`), issued on any request and authenticated by `Users/Login`. The backend is PHP.
- The login page's "Remember me" option leaves JS-readable cookies named **`userName`** and **`password`** in the browser (values not inspected). Avoid "Remember me" on shared computers.
- Responses wrap lists under a list key plus a count, e.g. `{"RuleNumberOfEntries":0,"Rules_List":[]}`; the radios list really is spelled **`Raidos_List`**.
- `wanIP` (Router/SysInfo) and `ip` (CM/SysInfo) are real JSON arrays.
- `Users/Type` returns **`2`** for `cusadmin` (`1` = MSO/ISP account, which unlocks extra controls in the UI). `Users/Manage` → `idleTime` in seconds (`600` default).
- `DHCP/Lan` carries `"id":1`, so its save (to `/1/Device/DHCP/1`) is sent with `_method=PUT`. `GET /1/Device/DHCP/1` also works.
- `GET` on `/1/Device/Firewall/DeviceFilter`, `/Firewall/Inbound`, `/Firewall/ServiceFilter` returns `errCode "001"`, `errMsg "Invalid Paramters."` (sic): these are write-only collection URLs; read the `/Rules`, `/Status`, `/Type` children instead.
- **Hidden-but-live APIs:** Fizz hides the pages, but the server answers (errCode 000): Keyword Filter (`Firewall/KeywordFilter/*`), MoCA, DOCSIS (`CM/DsInfo|UsInfo|DsOfdm|UsOfdm|SysInfo`), MTA/phone (`MTA/*`), RIP (`Routing`), Airtime Fairness (`WiFi/Radios/ATF*`), WAN, TR-069 (`Router/TR069`), access log (`AccessLogs`), firewall log (`Firewall/Logs`).
- `GET /1/Device/IpPass` leaks PHP object internals (keys like `\u0000*\u0000db`); ignore keys starting with `\u0000`.
- `Router/Capability` reports `RgBridgeHidden:"true"`, `EasyConnectOnOff:"false"`, `HnapOnOff:"OFF"`, `UsbOnOff:"OFF"`, `mode:"docsis"`.
- `CM/Version` reports `HitronCloudStatus:true` (the Fizz Wi-Fi cloud app link) and `MeshEnable:"0"`.

<a id="transport-auth-session"></a>
## 3. Transport, auth, session (from the UI code)

TRANSPORT / AUTH / SESSION CONVENTIONS - Hitron CODA-4680-FIZ (Fizz), firmware 7.3.5.1.2b21. Sources: lib/hitronSync.js, js/mainApp.js, login.html, index.html, lib/jquery.hitronext.js.

1. LAYOUT. The GUI is a single-page app. index.html is the shell. Each page is an HTML fragment '<template>.html', loaded with $('#maincontent').load('<hyperLink>.html') (mainApp.js:164 and :422). The fragment then runs $.getScript('js/<template>.js'). API paths are absolute, under /1/Device/... . A few legacy pages read from /data/*.asp and write to /goform/*. The stack is jQuery 1.8.3, a customised Backbone (lib/backbone.js is not in the download; the reset-on-fetch behaviour fits the 0.9.9/0.9.10 era) and underscore templates.

2. LOGIN (login.html:37-79).
- Request: POST /1/Device/Users/Login, Content-Type application/x-www-form-urlencoded, one field: model=<JSON text>.
- The JSON text is built by string concatenation, not JSON.stringify: '{"username":"' + escape(username) + '", "password":"' + escape(password) + '"}'. escape() is the legacy JavaScript function: it keeps A-Z a-z 0-9 @ * _ + - . / and turns other characters into %XX or %uXXXX. jQuery then URL-encodes the whole value again.
- There is no csrf field.
- Response: text, parsed with $.parseJSON. {"result":"success"} sends the browser to index.html#status_overview/m/1/s/0.
- Any other value of 'result' is used as a dict.js key for the message under 'Login Failed'. The JS does not list the possible values. Likely dict keys: Error_Username_Wrong 'Wrong username.', Error_Password_Wrong 'Wrong password.', Error_Username_And_Password_Null, Error_Length_Password_Username. An unknown key shows 'Undefined'.
- Client checks: both fields must be non-empty. Input maxlength: username 127, password 63.
- The JS never handles a session token, so the session must be a cookie set by the server. An API client must keep the cookie jar from the login response.
- GET /1/Device/CM/Version is called before login (login.html:103), so the UI assumes it works before login. **Live test: it does not. Without an authenticated session it returns 302 like every /1/Device endpoint.**

3. CSRF (mainApp.js:268-271).
- After index.html loads, it calls GET /1/Device/Users/CSRF?_=<random>, which returns {"CSRF":"<token>"}.
- The token is stored in the hidden <p id=csrf_token> and appended as csrf=<token> to every Backbone write.
- It is fetched once per index.html load, asynchronously. A write that runs before it returns sends an empty csrf=.
- The plain $.post calls send no csrf: Users/Login, Users/Logout, /goform/GuestLogin and /goform/UrlBlock.

4. BACKBONE READS (hitronSync.js:35-117).
- Request: GET <collection.url or model.url> with jQuery's cache-buster _=<ms timestamp> (cache:false), dataType json, no other parameters.
- Collections that declare listName expect an object that wraps the array under that key. Example: GET /1/Device/CM/DsInfo returns {"Freq_List":[{...},...]}.
- Evidence for this: mainApp.js:477 reads data.Users_list[0].idleTime from /1/Device/Users/Manage, whose collection declares listName 'Users_list' (admin_management.js:18). status_wireless.js:140 reads data.Hosts_List.
- Collections without listName accept a single object or an array; the pages use models[0].
- The listName for /1/Device/WiFi/Radios is misspelled 'Raidos_List' (status_wireless.js:4,27). The server key uses the same spelling (confirmed live).

5. BACKBONE WRITES.
- The HTTP verb is always POST, to model.postUrl, else collection.postUrl, else model.urlRoot.
- Content-Type application/x-www-form-urlencoded. Body, in jQuery $.param order: model=<JSON.stringify(model attributes)>&csrf=<token>[&_method=PUT|DELETE].
- Backbone 'update' and 'delete' also set the request header X-HTTP-Method-Override: PUT|DELETE.
- Create vs update comes from Backbone isNew(). A model with no 'id' attribute is a create (no _method). A model with an id is an update (_method=PUT). destroy() sends _method=DELETE.
- model.save(key,val) sets the attribute first, then serialises the WHOLE model: every field from the last GET plus any client-side additions.
- Rule tables on other pages are saved as one model whose <listName> attribute holds the full array, e.g. {"Rules_List":[...]}.
- The client does not send anything when nothing changed: it shows Info_Nothing_Changed 'Nothing changed.'.
- jQuery adds X-Requested-With: XMLHttpRequest to every one of these requests.

6. RESPONSES AND ERRORS.
- Write responses usually include errCode ('000' = OK) and errMsg. On the jQuery error path the pages show a generic 'Saving failed.'.
- If any Backbone response contains errMsg=='redirect' plus redirectUrl, the browser goes to redirectUrl, with 'http://' added if missing (hitronSync.js:109-117). login.html:253-261 does the same check on CM/Version.
- Session expiry: the server answers API calls with the login page instead of JSON. login.html contains the hidden text 'RedirectLoginIdentify' (login.html:268). jQuery reports 'parsererror'; hitronSync checks responseText.indexOf('RedirectLoginIdentify')>0, shows alert('Session timed out, please login!') and sets window.location='login.html' (hitronSync.js:60-71).
- An API client should treat a non-JSON body containing RedirectLoginIdentify as 'not logged in'.

7. IDLE TIMEOUT (client side, mainApp.js:475-492).
- GET /1/Device/Users/Manage?_=<random> returns {"Users_list":[{"idleTime":<seconds>,...}]}.
- A countdown starts at idleTime and ticks once per second. Every Backbone.sync call whose URL does not contain /1/Device/Users/Alive resets it (hitronSync.js:104-107). Plain $.get, $.post and $.getJSON do NOT reset it.
- At 0 the browser simply goes to login.html. There is no logout call.
- idleTime choices on Admin > Management: 60, 300, 600 (default), 1200, 1800, 3600, 7200 seconds.

8. CONNECTIVITY PROBE (mainApp.js:494-515).
- Every 60 s: synchronous GET /1/Device/Users/Alive?_=<random>, timeout 10 s. The response body is ignored.
- On any error: confirm('Connection failed, and page cannot be found.'), then location='/'.
- This call does not reset the client idle timer. Whether the server counts it as activity is unknown.

9. LOGOUT (mainApp.js:338-347). POST /1/Device/Users/Logout with an empty body and no csrf. The browser goes to login.html whether it succeeds or fails.

10. MENUS (mainApp.js:21-72 and 357-435; index.html:236-261).
- GET /1/Device/Menu/Main returns {"MenuList":[{index, tagName, langTagId, hyperLink, visible, selected, subIndex}]}.
- GET /1/Device/Menu/Sub returns {"SubMenuList":[{index, mainIndex, langTagId, hyperLink, visible, selected}]}: the submenus of the main menu the server currently has selected.
- Hash route: '#<hyperLink>/m/<mainIndex>/s/<subIndex>'.
- Changing the main menu: POST /1/Device/Menu/Main with model=<that menu item, index=<menuId>, subIndex=<subMenuId>, selected=true>. Then GET Menu/Sub and load the submenu flagged selected.
- Changing the submenu: POST /1/Device/Menu/Sub with model=<that submenu item, index=<subMenuId>, mainIndex=<menuId>, loadurl=<template id>, selected=true>. Then load <template>.html.
- The server remembers the current page. On reload, the page shown is the server's selected:true item, not the URL hash (goPage returns early while the menu list is empty).
- Items with visible:false are rendered hidden. This is how the ISP hides pages: on Fizz, Status > DOCSIS WAN, Status > MoCA and Advanced > DOCSIS, Spectrum, Speedtest and TR-069 are hidden.
- Labels: main menu $.tag_get('Menu_'+langTagId). Header $.tag_get('Title_'+langTagId) and $.tag_get('Subtitle_'+langTagId); for Status these are 'Status' and 'This menu shows the status of the device'. Submenu $.tag_get(langTagId).

11. OTHER SHELL CALLS.
- GET /1/Device/Users/Name returns {"Name":"<login name>"}. The name is shown cut to 8 characters.
- GET /1/Device/Menu/Battery returns {"BatteryMenuList":"<percent>"}; '101' means no battery.
- GET /1/Device/Menu/BatteryCharging returns {"BatteryChargingList":"Charge"|"Discharge"}.
- GET /1/Device/CM/Version returns:
  - modelName, webType, vendorName, ssidRepeat
  - wifiChip: 'qca', 'mtlk', ...
  - DeploymentName: VIDEOTRON* gives Fizz branding; other values include ROGERS and RETAIL
  - MeshEnable: '0' or '1'
  - QRCodeURLIOS, QRCodeURLAndroid, HitronCloudStatus
  - GuiStyle: 'BLUE' or 'RED' (Chita only)
- GET /1/Device/Users/Type returns {"Type":"1"} when the logged-in user is the MSO account. Used by Basic > Capability and Basic > MoCA.
- Name, Battery, BatteryCharging and Users/Manage are read with $.get plus $.parseJSON, so the server may send them as text.

12. LANGUAGE.
- lib/dict.js defines $.hitron.languages.lang_en_US and lang_fr_CA.
- The language is purely client side: cookie LANG_COOKIE=en_US|fr_CA (path=/, about 2000 days). Switching sets the cookie and reloads the page; there is no API call.
- In lang_load(), every element with class langTag gets innerHTML = dict[id]. $.tag_get(id) returns the string, or 'Undefined'.

13. CLIENT-ONLY COOKIES.
- LANG_COOKIE.
- modelname.
- isEdit, isEdit1, isEdit2, isEdit3: '0'/'1' unsaved-changes flags. They trigger 'You have unsaved changes, are you sure to leave page?'.
- userName and password: the credentials, escape()d but otherwise plaintext, kept for 30 days when 'Remember me on this computer' is ticked.

14. SHARED VALIDATORS (lib/jquery.hitronext.js, used by other pages).
- checkInInput(val,min,max): integer in range, no leading zero.
- checkIpInput: first octet 1-223, middle octets 0-255, last octet 1-254 (0-254 for 'StaticRoute'). The 'hasReserve' mode accepts any plain dotted quad.
- checkMaskInput: contiguous, non-zero mask.
- checkMacAddress: xx:xx:xx:xx:xx:xx, not all zeros and not all FF.
- checkIpv6Address: optional prefix /20 to /128; with filter_res it rejects ::, ::1, ::ffff/96 and fe8x.
- checkPort: integer 1-65535.
- checkSsidName: allowed printable character set.
- checkSsidPassphrase: ASCII 32-126.
- specialCharacterCheck: ASCII 33-126.
- checkServiceName: [A-Za-z0-9-_]{1,64}.
- checkPFruleName and checkServiceNameWithSpecial: 1-64 printable characters.
- checkDomainName: returns 0 if valid, or -1, -2 or -3.
- checkDhcpRange: returns true, or -1 to -6.
- checkSameSubnet, checkIpRange.
- String.prototype.unicEscape: %uXXXX encoding.

15. MODEL HELPERS.
- isChita: modelName or webType ends with 'CHITA'; switches to dict_chita.js and a different layout.
- isVideotron: DeploymentName starts with 'VIDEOTRON'; gives the Fizz logo, a link to https://fizz.ca and the videotron CSS.
- isCoda4680, isCoda5519 (CODA-5*), isRogers, isCodaRog.

<a id="endpoint-index"></a>
## 4. Endpoint index

Legend — **Read-safe**: a GET with no side effects (no scan/test start, no secret download). **Live**: result of the logged-in GET on 2026-12-04/05. **Pages** link to the page reference.

### AccessLogs
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/AccessLogs`](#ep-get-1-device-accesslogs) | read | yes | ✅ errCode 000 | [admin_log](fizz-cusadmin-pages-and-help.md#page-admin_log) |
| POST (_method=PUT) | [`/1/Device/AccessLogs`](#ep-post-1-device-accesslogs) | action | no (write) | — | [admin_log](fizz-cusadmin-pages-and-help.md#page-admin_log) |

### Advanced
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Advanced/AdvancedSwitch`](#ep-get-1-device-advanced-advancedswitch) | read | yes | ✅ errCode 000 | [advanced_switch](fizz-cusadmin-pages-and-help.md#page-advanced_switch) |
| POST (_method=PUT) | [`/1/Device/Advanced/AdvancedSwitch`](#ep-post-1-device-advanced-advancedswitch) | write | no (write) | — | [advanced_switch](fizz-cusadmin-pages-and-help.md#page-advanced_switch) |

### CM
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/CM/DsInfo`](#ep-get-1-device-cm-dsinfo) | read | yes | ✅ errCode 000 | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| POST | [`/1/Device/CM/DsInfo`](#ep-post-1-device-cm-dsinfo) | action | no (write) | — | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| GET | [`/1/Device/CM/DsOfdm`](#ep-get-1-device-cm-dsofdm) | read | yes | ✅ errCode 000 | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| POST | [`/1/Device/CM/Reboot`](#ep-post-1-device-cm-reboot) ⚠️ | action | no (write) | — | [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup), [admin_devreboot](fizz-cusadmin-pages-and-help.md#page-admin_devreboot) |
| GET | [`/1/Device/CM/SysInfo`](#ep-get-1-device-cm-sysinfo) | read | yes | ✅ errCode 000 | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| GET | [`/1/Device/CM/UsInfo`](#ep-get-1-device-cm-usinfo) | read | yes | ✅ errCode 000 | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| GET | [`/1/Device/CM/UsOfdm`](#ep-get-1-device-cm-usofdm) | read | yes | ✅ errCode 000 | [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) |
| GET | [`/1/Device/CM/Version`](#ep-get-1-device-cm-version) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session), [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns) |

### DDNS
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/DDNS`](#ep-get-1-device-ddns) | read | yes | ✅ errCode 000 | [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) |
| POST (_method=PUT) | [`/1/Device/DDNS`](#ep-post-1-device-ddns) | write | no (write) | — | [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) |
| GET | [`/1/Device/DDNS/Status`](#ep-get-1-device-ddns-status) | read | yes | ✅ errCode 000 | [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) |

### DHCP
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/DHCP/1`](#ep-get-1-device-dhcp-1) | read | yes | ✅ errCode 000 | — |
| POST (_method=PUT) | [`/1/Device/DHCP/1`](#ep-post-1-device-dhcp-1) | write | no (write) | — | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) |
| GET | [`/1/Device/DHCP/Lan`](#ep-get-1-device-dhcp-lan) | read | yes | ✅ errCode 000 | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan), [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan), [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) |
| GET | [`/1/Device/DHCP/Reservation`](#ep-get-1-device-dhcp-reservation) | read | yes | ✅ errCode 000 | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) |
| POST (_method=PUT) | [`/1/Device/DHCP/Reservation`](#ep-post-1-device-dhcp-reservation) | write | no (write) | — | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) |
| GET | [`/1/Device/DHCP/WIFI`](#ep-get-1-device-dhcp-wifi) | read | yes | ✅ errCode 000 | [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) |
| POST (_method=PUT) | [`/1/Device/DHCP/WIFI`](#ep-post-1-device-dhcp-wifi) | write | no (write) | — | [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) |

### DNS
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/DNS`](#ep-get-1-device-dns) | read | yes | ✅ errCode 000 | [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns), [basic_dns](fizz-cusadmin-pages-and-help.md#page-basic_dns) |
| POST (_method=PUT) | [`/1/Device/DNS`](#ep-post-1-device-dns) | write | no (write) | — | [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns), [basic_dns](fizz-cusadmin-pages-and-help.md#page-basic_dns) |

### Diagnostics
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| POST (_method=PUT) | [`/1/Device/Diagnostics/Cancel`](#ep-post-1-device-diagnostics-cancel) | action | no (write) | — | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| GET | [`/1/Device/Diagnostics/DiagInfo`](#ep-get-1-device-diagnostics-diaginfo) | read | yes | ✅ errCode 000 | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| POST (_method=PUT) | [`/1/Device/Diagnostics/Ping`](#ep-post-1-device-diagnostics-ping) | action | no (write) | — | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| POST (_method=PUT) | [`/1/Device/Diagnostics/Speedtest`](#ep-post-1-device-diagnostics-speedtest) | action | no (write) | — | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| POST (_method=PUT) | [`/1/Device/Diagnostics/TraceRoute`](#ep-post-1-device-diagnostics-traceroute) | action | no (write) | — | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| GET | [`/1/Device/Diagnostics/{test}`](#ep-get-1-device-diagnostics-test) | read | yes | ✅ errCode 000 | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |

### Firewall
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Firewall/DeviceFilter`](#ep-get-1-device-firewall-devicefilter) | read | yes | ⚠️ errCode 001 (Invalid Paramters.) | — |
| POST (_method=PUT) | [`/1/Device/Firewall/DeviceFilter`](#ep-post-1-device-firewall-devicefilter) | write | no (write) | — | [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) |
| GET | [`/1/Device/Firewall/DeviceFilter/Rules`](#ep-get-1-device-firewall-devicefilter-rules) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) |
| GET | [`/1/Device/Firewall/DeviceFilter/Type`](#ep-get-1-device-firewall-devicefilter-type) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) |
| GET | [`/1/Device/Firewall/Inbound`](#ep-get-1-device-firewall-inbound) | read | yes | ⚠️ errCode 001 (Invalid Paramters.) | — |
| POST (_method=PUT) | [`/1/Device/Firewall/Inbound`](#ep-post-1-device-firewall-inbound) | write | no (write) | — | [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) |
| GET | [`/1/Device/Firewall/Inbound/Rules`](#ep-get-1-device-firewall-inbound-rules) | read | yes | ✅ errCode 000 | [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) |
| GET | [`/1/Device/Firewall/Inbound/Status`](#ep-get-1-device-firewall-inbound-status) | read | yes | ✅ errCode 000 | [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) |
| GET | [`/1/Device/Firewall/KeywordFilter/Rules`](#ep-get-1-device-firewall-keywordfilter-rules) | read | yes | ✅ errCode 000 | [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) |
| GET | [`/1/Device/Firewall/KeywordFilter/Status`](#ep-get-1-device-firewall-keywordfilter-status) | read | yes | ✅ errCode 000 | [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) |
| GET | [`/1/Device/Firewall/KeywordFilter/TrustRules`](#ep-get-1-device-firewall-keywordfilter-trustrules) | read | yes | ✅ errCode 000 | [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) |
| GET | [`/1/Device/Firewall/Level`](#ep-get-1-device-firewall-level) | read | yes | ✅ errCode 000 | [security_firewall](fizz-cusadmin-pages-and-help.md#page-security_firewall) |
| POST (_method=PUT) | [`/1/Device/Firewall/Level`](#ep-post-1-device-firewall-level) | write | no (write) | — | [security_firewall](fizz-cusadmin-pages-and-help.md#page-security_firewall) |
| GET | [`/1/Device/Firewall/Logs`](#ep-get-1-device-firewall-logs) | read | yes | ✅ errCode 000 | [security_log](fizz-cusadmin-pages-and-help.md#page-security_log) |
| POST (_method=PUT) | [`/1/Device/Firewall/Logs`](#ep-post-1-device-firewall-logs) | action | no (write) | — | [security_log](fizz-cusadmin-pages-and-help.md#page-security_log) |
| GET | [`/1/Device/Firewall/ServiceFilter`](#ep-get-1-device-firewall-servicefilter) | read | yes | ⚠️ errCode 001 (Invalid Paramters.) | — |
| POST (_method=PUT) | [`/1/Device/Firewall/ServiceFilter`](#ep-post-1-device-firewall-servicefilter) | write | no (write) | — | [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) |
| GET | [`/1/Device/Firewall/ServiceFilter/Rules`](#ep-get-1-device-firewall-servicefilter-rules) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) |
| GET | [`/1/Device/Firewall/ServiceFilter/Status`](#ep-get-1-device-firewall-servicefilter-status) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) |
| GET | [`/1/Device/Firewall/ServiceFilter/TrustRules`](#ep-get-1-device-firewall-servicefilter-trustrules) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) |
| GET | [`/1/Device/Firewall/VPN`](#ep-get-1-device-firewall-vpn) | read | yes | ✅ errCode 000 | [security_vpnpt](fizz-cusadmin-pages-and-help.md#page-security_vpnpt) |
| POST (_method=PUT) | [`/1/Device/Firewall/VPN`](#ep-post-1-device-firewall-vpn) | write | no (write) | — | [security_vpnpt](fizz-cusadmin-pages-and-help.md#page-security_vpnpt) |

### Hosts
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Hosts`](#ep-get-1-device-hosts) | read | yes | ✅ errCode 000 | [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless), [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access), [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| POST (_method=PUT) | [`/1/Device/Hosts/Pause`](#ep-post-1-device-hosts-pause) | action | no (write) | — | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) |
| GET | [`/1/Device/Hosts/{start}`](#ep-get-1-device-hosts-start) | read | yes | — | [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan), [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) |

### IpPass
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/IpPass`](#ep-get-1-device-ippass) | read | yes | ✅ errCode 000 | [admin_ippass](fizz-cusadmin-pages-and-help.md#page-admin_ippass) |
| POST (_method=PUT) | [`/1/Device/IpPass`](#ep-post-1-device-ippass) ⚠️ | write | no (write) | — | [admin_ippass](fizz-cusadmin-pages-and-help.md#page-admin_ippass) |

### MTA
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/MTA/CallLog/{line}`](#ep-get-1-device-mta-calllog-line) | read | yes | ✅ errCode 000 | [mta_calllog](fizz-cusadmin-pages-and-help.md#page-mta_calllog) |
| GET | [`/1/Device/MTA/DhcpInfo`](#ep-get-1-device-mta-dhcpinfo) | read | yes | ✅ errCode 000 | [mta_dhcp](fizz-cusadmin-pages-and-help.md#page-mta_dhcp) |
| GET | [`/1/Device/MTA/DynamicServiceFlow`](#ep-get-1-device-mta-dynamicserviceflow) | read | yes | ✅ errCode 000 | [mta_serviceflow](fizz-cusadmin-pages-and-help.md#page-mta_serviceflow) |
| GET | [`/1/Device/MTA/ServiceFlow`](#ep-get-1-device-mta-serviceflow) | read | yes | ✅ errCode 000 | [mta_serviceflow](fizz-cusadmin-pages-and-help.md#page-mta_serviceflow) |
| GET | [`/1/Device/MTA/StatusInfo`](#ep-get-1-device-mta-statusinfo) | read | yes | ✅ errCode 000 | [mta_linestatus](fizz-cusadmin-pages-and-help.md#page-mta_linestatus) |

### Menu
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Menu/Battery`](#ep-get-1-device-menu-battery) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Menu/BatteryCharging`](#ep-get-1-device-menu-batterycharging) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Menu/Main`](#ep-get-1-device-menu-main) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| POST | [`/1/Device/Menu/Main`](#ep-post-1-device-menu-main) | session | no (write) | — | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Menu/Sub`](#ep-get-1-device-menu-sub) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| POST | [`/1/Device/Menu/Sub`](#ep-post-1-device-menu-sub) | session | no (write) | — | [session](fizz-cusadmin-pages-and-help.md#page-session) |

### MoCA
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/MoCA`](#ep-get-1-device-moca) | read | yes | ✅ errCode 000 | [status_moca](fizz-cusadmin-pages-and-help.md#page-status_moca), [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) |
| POST (_method=PUT) | [`/1/Device/MoCA`](#ep-post-1-device-moca) | write | no (write) | — | [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) |
| GET | [`/1/Device/MoCA/MocaNode`](#ep-get-1-device-moca-mocanode) | read | yes | ✅ errCode 000 | [status_moca](fizz-cusadmin-pages-and-help.md#page-status_moca) |

### Router
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Router/Backup`](#ep-get-1-device-router-backup) | download | no — side effects / secrets | — | [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) |
| POST | [`/1/Device/Router/Backup/Restore`](#ep-post-1-device-router-backup-restore) ⚠️ | action, upload | no (write) | — | [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) |
| POST | [`/1/Device/Router/Backup/Upload`](#ep-post-1-device-router-backup-upload) ⚠️ | upload | no (write) | — | [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) |
| GET | [`/1/Device/Router/Capability`](#ep-get-1-device-router-capability) | read | yes | ✅ errCode 000 | [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability), [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| POST (_method=PUT) | [`/1/Device/Router/Capability`](#ep-post-1-device-router-capability) ⚠️ | write | no (write) | — | [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability) |
| GET | [`/1/Device/Router/DMZ`](#ep-get-1-device-router-dmz) | read | yes | ✅ errCode 000 | [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz) |
| POST (_method=PUT) | [`/1/Device/Router/DMZ`](#ep-post-1-device-router-dmz) | write | no (write) | — | [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz) |
| GET | [`/1/Device/Router/Location`](#ep-get-1-device-router-location) | read | yes | ✅ errCode 000 | [advanced_location](fizz-cusadmin-pages-and-help.md#page-advanced_location) |
| POST (_method=PUT) | [`/1/Device/Router/Location`](#ep-post-1-device-router-location) | write | no (write) | — | [advanced_location](fizz-cusadmin-pages-and-help.md#page-advanced_location) |
| GET | [`/1/Device/Router/PortForward`](#ep-get-1-device-router-portforward) | read | yes | ✅ errCode 000 | [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) |
| POST (_method=DELETE / _method=PUT or plain) | [`/1/Device/Router/PortForward`](#ep-post-1-device-router-portforward) | write | no (write) | — | [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) |
| GET | [`/1/Device/Router/PortForward/Status`](#ep-get-1-device-router-portforward-status) | read | yes | ✅ errCode 000 | [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) |
| GET | [`/1/Device/Router/PortForward/all`](#ep-get-1-device-router-portforward-all) | read | yes | ✅ errCode 000 | [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) |
| GET | [`/1/Device/Router/PortTrigger`](#ep-get-1-device-router-porttrigger) | read | yes | ✅ errCode 000 | [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) |
| POST (_method=DELETE / _method=PUT or plain) | [`/1/Device/Router/PortTrigger`](#ep-post-1-device-router-porttrigger) | write | no (write) | — | [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) |
| GET | [`/1/Device/Router/PortTrigger/Status`](#ep-get-1-device-router-porttrigger-status) | read | yes | ✅ errCode 000 | [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) |
| GET | [`/1/Device/Router/PortTrigger/all`](#ep-get-1-device-router-porttrigger-all) | read | yes | ✅ errCode 000 | [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) |
| GET | [`/1/Device/Router/SysInfo`](#ep-get-1-device-router-sysinfo) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [status_system](fizz-cusadmin-pages-and-help.md#page-status_system) |
| GET | [`/1/Device/Router/TR069`](#ep-get-1-device-router-tr069) | read | yes | ✅ errCode 000 | [advanced_tr069](fizz-cusadmin-pages-and-help.md#page-advanced_tr069) |
| POST (_method=PUT) | [`/1/Device/Router/TR069`](#ep-post-1-device-router-tr069) | write | no (write) | — | [advanced_tr069](fizz-cusadmin-pages-and-help.md#page-advanced_tr069) |

### Routing
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Routing`](#ep-get-1-device-routing) | read | yes | ✅ errCode 000 | [advanced_rip](fizz-cusadmin-pages-and-help.md#page-advanced_rip) |
| POST (_method=PUT) | [`/1/Device/Routing`](#ep-post-1-device-routing) | write | no (write) | — | [advanced_rip](fizz-cusadmin-pages-and-help.md#page-advanced_rip) |
| GET | [`/1/Device/Routing/staticRouter`](#ep-get-1-device-routing-staticrouter) | read | yes | ✅ errCode 000 | [advanced_route](fizz-cusadmin-pages-and-help.md#page-advanced_route) |
| POST (_method=DELETE / _method=PUT) | [`/1/Device/Routing/staticRouter`](#ep-post-1-device-routing-staticrouter) | write | no (write) | — | [advanced_route](fizz-cusadmin-pages-and-help.md#page-advanced_route) |

### Time
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Time`](#ep-get-1-device-time) | read | yes | ✅ errCode 000 | [admin_timesetting](fizz-cusadmin-pages-and-help.md#page-admin_timesetting) |
| POST (_method=PUT) | [`/1/Device/Time`](#ep-post-1-device-time) | write | no (write) | — | [admin_timesetting](fizz-cusadmin-pages-and-help.md#page-admin_timesetting) |

### USB
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/USB`](#ep-get-1-device-usb) | read | yes | ✅ errCode 000 | [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) |
| POST (_method=PUT) | [`/1/Device/USB`](#ep-post-1-device-usb) | write | no (write) | — | [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) |
| POST (_method=PUT) | [`/1/Device/USB/Eject`](#ep-post-1-device-usb-eject) ⚠️ | action | no (write) | — | [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) |
| GET | [`/1/Device/USB/List`](#ep-get-1-device-usb-list) | read | yes | ✅ errCode 000 | [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) |

### Users
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/Users/Alive`](#ep-get-1-device-users-alive) | session | yes | — | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Users/CSRF`](#ep-get-1-device-users-csrf) | session | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| POST | [`/1/Device/Users/Login`](#ep-post-1-device-users-login) | session | no (write) | — | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| POST | [`/1/Device/Users/Logout`](#ep-post-1-device-users-logout) ⚠️ | session | no (write) | — | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Users/Manage`](#ep-get-1-device-users-manage) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session), [admin_management](fizz-cusadmin-pages-and-help.md#page-admin_management) |
| POST | [`/1/Device/Users/Manage`](#ep-post-1-device-users-manage) ⚠️ | write | no (write) | — | [admin_management](fizz-cusadmin-pages-and-help.md#page-admin_management) |
| GET | [`/1/Device/Users/Name`](#ep-get-1-device-users-name) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session) |
| GET | [`/1/Device/Users/Type`](#ep-get-1-device-users-type) | read | yes | ✅ errCode 000 | [session](fizz-cusadmin-pages-and-help.md#page-session), [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability), [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) |

### WAN
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/WAN`](#ep-get-1-device-wan) | read | yes | ✅ errCode 000 | [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan) |
| POST (_method=PUT) | [`/1/Device/WAN`](#ep-post-1-device-wan) | write | no (write) | — | [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan) |

### WiFi
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/1/Device/WiFi/AccessControl`](#ep-get-1-device-wifi-accesscontrol) | read | yes | ✅ errCode 000 | [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) |
| POST (_method=PUT) | [`/1/Device/WiFi/AccessControl`](#ep-post-1-device-wifi-accesscontrol) | write | no (write) | — | [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) |
| GET | [`/1/Device/WiFi/AccessControl/Status`](#ep-get-1-device-wifi-accesscontrol-status) | read | yes | ✅ errCode 000 | [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) |
| GET | [`/1/Device/WiFi/Client`](#ep-get-1-device-wifi-client) | read | yes | ✅ errCode 000 | [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) |
| GET | [`/1/Device/WiFi/Client/SSIDs`](#ep-get-1-device-wifi-client-ssids) | read | yes | ✅ errCode 000 | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| GET | [`/1/Device/WiFi/Client/{radio}`](#ep-get-1-device-wifi-client-radio) | read | yes | ✅ errCode 000 | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| GET | [`/1/Device/WiFi/Download`](#ep-get-1-device-wifi-download) | download | yes | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| GET | [`/1/Device/WiFi/GuestSSID`](#ep-get-1-device-wifi-guestssid) | read | yes | ✅ errCode 000 | [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| POST | [`/1/Device/WiFi/GuestSSID/BackImage`](#ep-post-1-device-wifi-guestssid-backimage) | upload | no (write) | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| GET | [`/1/Device/WiFi/Radios`](#ep-get-1-device-wifi-radios) | read | yes | ✅ errCode 000 | [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| GET | [`/1/Device/WiFi/Radios/ATF`](#ep-get-1-device-wifi-radios-atf) | read | yes | ✅ errCode 000 | [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) |
| POST (_method=PUT) | [`/1/Device/WiFi/Radios/ATF`](#ep-post-1-device-wifi-radios-atf) | write | no (write) | — | [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) |
| GET | [`/1/Device/WiFi/Radios/ATFSSID`](#ep-get-1-device-wifi-radios-atfssid) | read | yes | ✅ errCode 000 | [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) |
| GET | [`/1/Device/WiFi/Radios/Advanced`](#ep-get-1-device-wifi-radios-advanced) | read | yes | ✅ errCode 000 | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| POST (_method=PUT) | [`/1/Device/WiFi/Radios/Advanced`](#ep-post-1-device-wifi-radios-advanced) | write | no (write) | — | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| GET | [`/1/Device/WiFi/Radios/Survey`](#ep-get-1-device-wifi-radios-survey) | read | no — side effects / secrets | — | [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless), [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| POST (_method=PUT) | [`/1/Device/WiFi/Radios/Survey`](#ep-post-1-device-wifi-radios-survey) | action | no (write) | — | [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) |
| GET | [`/1/Device/WiFi/Radios/Survey/{radio}`](#ep-get-1-device-wifi-radios-survey-radio) | read | yes | — | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| POST (_method=PUT) | [`/1/Device/WiFi/Radios/Survey/{radio}`](#ep-post-1-device-wifi-radios-survey-radio) | action | no (write) | — | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| GET | [`/1/Device/WiFi/SSIDs`](#ep-get-1-device-wifi-ssids) | read | yes | ✅ errCode 000 | [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview), [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| POST (_method=PUT) | [`/1/Device/WiFi/Save`](#ep-post-1-device-wifi-save) ⚠️ | write | no (write) | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| POST | [`/1/Device/WiFi/TermsUpload`](#ep-post-1-device-wifi-termsupload) | upload | no (write) | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| GET | [`/1/Device/WiFi/WPS`](#ep-get-1-device-wifi-wps) | read | yes | ✅ errCode 000 | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |
| POST (_method=PUT) | [`/1/Device/WiFi/WPS`](#ep-post-1-device-wifi-wps) | action | no (write) | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |

### Guest portal (legacy)
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/app/controllers/guest_terms.php`](#ep-get-app-controllers-guest-terms-php) | read | yes | — | [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) |
| GET | [`/webpages/guest/app/controllers/guest_terms.php`](#ep-get-webpages-guest-app-controllers-guest-terms-php) | read | yes | — | [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) |

### Legacy ASP / goform
| Method | Path | Kind | Read-safe | Live | UI pages |
|---|---|---|---|---|---|
| GET | [`/data/getAdminAc.asp`](#ep-get-data-getadminac-asp) | read | yes | — | [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) |
| GET | [`/data/getDocsis.asp`](#ep-get-data-getdocsis-asp) | read | yes | — | [advanced_docsis](fizz-cusadmin-pages-and-help.md#page-advanced_docsis) |
| GET | [`/data/getRemoteAllowAllStatus.asp`](#ep-get-data-getremoteallowallstatus-asp) | read | yes | — | [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) |
| GET | [`/data/getRemoteList.asp`](#ep-get-data-getremotelist-asp) | read | yes | — | [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) |
| GET | [`/data/getSpeedTestResult.asp`](#ep-get-data-getspeedtestresult-asp) | read | yes | — | [advanced_speedtest](fizz-cusadmin-pages-and-help.md#page-advanced_speedtest) |
| GET | [`/data/mta_diagnostics.asp`](#ep-get-data-mta-diagnostics-asp) | read | yes | — | [mta_diagnostics](fizz-cusadmin-pages-and-help.md#page-mta_diagnostics) |
| POST | [`/goform/Basic`](#ep-post-goform-basic) | write | no (write) | — | [advanced_docsis](fizz-cusadmin-pages-and-help.md#page-advanced_docsis) |
| POST | [`/goform/GuestLogin`](#ep-post-goform-guestlogin) | session | no (write) | — | [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) |
| POST (_method=PUT) | [`/goform/RemoteListCollection`](#ep-post-goform-remotelistcollection) | write | no (write) | — | [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) |
| POST | [`/goform/SpeedTest`](#ep-post-goform-speedtest) | action | no (write) | — | [advanced_speedtest](fizz-cusadmin-pages-and-help.md#page-advanced_speedtest) |
| POST | [`/goform/UrlBlock`](#ep-post-goform-urlblock) | session | no (write) | — | [url_block](fizz-cusadmin-pages-and-help.md#page-url_block) |
| GET | [`/webpages/data/getWmminfo.asp`](#ep-get-webpages-data-getwmminfo-asp) | read | yes | — | [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) |
| GET | [`/webpages/data/system_model.asp`](#ep-get-webpages-data-system-model-asp) | read | yes | — | [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) |
| GET | [`/webpages/data/user_type.asp`](#ep-get-webpages-data-user-type-asp) | read | yes | — | [url_block](fizz-cusadmin-pages-and-help.md#page-url_block) |
| GET | [`/webpages/data/vpn.asp`](#ep-get-webpages-data-vpn-asp) | read | no — side effects / secrets | — | [security_vpn](fizz-cusadmin-pages-and-help.md#page-security_vpn) |
| POST (_method=PUT) | [`/webpages/goform/Vpn`](#ep-post-webpages-goform-vpn) | write | no (write) | — | [security_vpn](fizz-cusadmin-pages-and-help.md#page-security_vpn) |

**Totals:** 153 method+path operations on 117 paths; 79 GET operations verified live.

<a id="endpoint-details"></a>
## 5. Endpoint details
### AccessLogs
<a id="ep-get-1-device-accesslogs"></a>
#### `GET /1/Device/AccessLogs`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_log](fizz-cusadmin-pages-and-help.md#page-admin_log) (hidden (intended Admin > Access Logs))

- **Purpose** (admin_log): Read the web access log
- **Request format** (admin_log): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].index` | string\|number |  | Row number | UI + live | 1 |
| `[].username` | string |  | Login username | UI + live | ‹redacted› |
| `[].time` | string |  | Timestamp | UI + live | ‹redacted› |
| `[].ip` | string |  | Client IP | UI + live | ‹redacted› |
| `[].way` | string |  | Access method (e.g. HTTP/HTTPS/LAN/WAN) | UI + live | "WEB" |
| `LogNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 31 |
- **Source:** js/admin_log.js:4-9 (listName 'Log_List'), :28, :46; admin_log.html:45-51

<a id="ep-post-1-device-accesslogs"></a>
#### `POST (_method=PUT) /1/Device/AccessLogs`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_log](fizz-cusadmin-pages-and-help.md#page-admin_log) (hidden (intended Admin > Access Logs))

- **Purpose** (admin_log): Clear the access log
- **Request format** (admin_log): model=<JSON array of the currently loaded log entries, possibly []>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

- **Notes** (admin_log): Re-fetches the log on success
- **Source:** js/admin_log.js:48-55 (logInfoList.sync('update', logInfoList))

### Advanced
<a id="ep-get-1-device-advanced-advancedswitch"></a>
#### `GET /1/Device/Advanced/AdvancedSwitch`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [advanced_switch](fizz-cusadmin-pages-and-help.md#page-advanced_switch) (Advanced > Switch Setup)

- **Purpose** (advanced_switch): Per-port switch status and configuration.
- **Request format** (advanced_switch): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `advSwitch_List` | array |  | Ports (listName, unwrapped) | UI code |  |
| `advSwitch_List[].portId` | string\|number |  | Port number/label | UI + live | 1 |
| `advSwitch_List[].linked` | string | 'Linked' \| other | Link state | UI + live | "Linked" |
| `advSwitch_List[].portConf` | string | 0-6 | Configured speed/duplex | UI + live | null |
| `advSwitch_List[].sup2500` | bool/string |  | Port supports 2.5G (truthy) | UI + live | false |
| `advSwitch_List[].speed` | string |  | Negotiated speed text | UI + live | "1000M" |
| `advSwitch_List[].duplex` | string | Full \| Half | Negotiated duplex | UI + live | "Full" |
| `advSwitch_List[].power` | string | ON \| OFF | Port enabled | UI + live | "ON" |
| `advSwitch_List[].neg` | str |  | (not used by the web UI; observed in the live response) | live only | "Auto" |
| `advSwitch_List[].ifname` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `advSwitch_List[].isWan` | bool |  | (not used by the web UI; observed in the live response) | live only | false |
- **Source:** js/advanced_switch.js:2-6, 84-92

<a id="ep-post-1-device-advanced-advancedswitch"></a>
#### `POST (_method=PUT) /1/Device/Advanced/AdvancedSwitch`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_switch](fizz-cusadmin-pages-and-help.md#page-advanced_switch) (Advanced > Switch Setup)

- **Purpose** (advanced_switch): Save the port speed/duplex and enable state for all ports.
- **Request format** (advanced_switch): application/x-www-form-urlencoded: model=<JSON ARRAY of all port objects>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with collection.sync('update').

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[].portId` | string\|number |  | Port |
| `model[].portConf` | string | '0'..'6' ('1' only on 2.5G ports) | Speed/duplex config |
| `model[].power` | string | ON \| OFF | Port enable |
| `model[].linked,speed,duplex,sup2500` | various |  | Echoed back from the GET |

- **Notes** (advanced_switch): Turning a port OFF can cut off the browser if it is connected through that port. The success alert appears after a 2 s setTimeout.
- **Source:** js/advanced_switch.js:58-80

### CM
<a id="ep-get-1-device-cm-dsinfo"></a>
#### `GET /1/Device/CM/DsInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): Downstream SC-QAM channels
- **Request format** (status_docsis_wan): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Freq_List` | array |  | Wrapper key | UI code |  |
| `portId` | string |  | Port ID | UI + live | "1" |
| `frequency` | string |  | Hz | UI + live | "597000000" |
| `modulation` | string |  | e.g. 256QAM | UI + live | "QAM256" |
| `signalStrength` | string |  | dBmV | UI + live | "-5.000" |
| `channelId` | string |  | Channel ID | UI + live | "8" |
| `snr` | string |  | dB | UI + live | "37.355" |
| `dsoctets` | string |  | Bytes | UI + live | "1395593584" |
| `correcteds` | string |  | Corrected codewords | UI + live | "7" |
| `uncorrect` | string |  | Uncorrectable codewords | UI + live | "30" |
- **Source:** js/status_docsis_wan.js:13-18,121,143-148

<a id="ep-post-1-device-cm-dsinfo"></a>
#### `POST /1/Device/CM/DsInfo`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): Reset downstream FEC (corrected/uncorrectable) counters
- **Request format** (status_docsis_wan): form: model=<JSON of first Freq_List row + {"resetval":"1"}>&csrf=<token> (adds &_method=PUT and X-HTTP-Method-Override only if the row carries an 'id' attribute)

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `resetval` | string | '1' | Reset trigger |
| `<other>` | mixed |  | All attributes of downstream row 0 (portId, frequency, ...) echoed back |

- **Notes** (status_docsis_wan): On success the DS table is cleared and re-fetched. The button stays disabled until the re-fetch succeeds; there is no error handler.
- **Source:** js/status_docsis_wan.js:170-178 (postUrl at :16)

<a id="ep-get-1-device-cm-dsofdm"></a>
#### `GET /1/Device/CM/DsOfdm`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): DOCSIS 3.1 OFDM downstream
- **Request format** (status_docsis_wan): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `OFDMs_List` | array |  | Wrapper key | UI code |  |
| `receive` | string |  | Receiver | UI + live | 0 |
| `ffttype` | string |  | FFT type | UI + live | "4K" |
| `Subcarr0freqFreq` | string |  | Subcarrier 0 frequency (MHz) | UI + live | " 647600000" |
| `plclock` | string |  | PLC locked | UI + live | "YES" |
| `ncplock` | string |  | NCP locked | UI + live | "YES" |
| `mdc1lock` | string |  | MDC1 locked | UI + live | "YES" |
| `plclocation` | string |  | PLC location | UI + live | ‹redacted› |
| `occupiedbw` | string |  | Occupied BW (MHz) | UI + live | "715.9 ~ 784.1" |
| `datasubcarriers` | string |  | Data subcarriers | UI + live | "1331" |
| `plcpower` | string |  | PLC power (dBmV) | UI + live | " -0.599998" |
| `OFDMs_List[].subcarrier` | str |  | (not used by the web UI; observed in the live response) | live only | " 647600000" |
- **Source:** js/status_docsis_wan.js:26-30,124,150-155

<a id="ep-post-1-device-cm-reboot"></a>
#### `POST /1/Device/CM/Reboot`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) (Admin > Backup), [admin_devreboot](fizz-cusadmin-pages-and-help.md#page-admin_devreboot) (Admin > Device Reset)

> ⚠️ REBOOTS or FACTORY-RESETS the gateway depending on the model body

- **Purpose** (admin_backup): Reboot after a config restore (step 3)
- **Purpose** (admin_devreboot): REBOOT the gateway
- **Purpose** (admin_devreboot): FACTORY RESET the gateway (wipes all settings, then reboots)
- **Request format** (admin_backup): POST form-urlencoded: model=<JSON>&csrf=<token>. JSON = the same model object with 'restoreReset':'1' added: {"filename":"<name>","restoreReset":"1"}, plus any attributes Backbone merged in from the Restore response.
- **Request format** (admin_devreboot): POST application/x-www-form-urlencoded: model={"reboot":"1"}&csrf=<#csrf_token>. This is a Backbone 'create' (new model, no id), so there is no _method or override header. The URL comes from urlRoot.
- **Request format** (admin_devreboot): POST application/x-www-form-urlencoded: model={"factoryReset":"1"}&csrf=<#csrf_token>. Backbone 'create', no _method.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `restoreReset` | string | "1" | Reboot because of a restore |
| `filename` | string |  | Carried over from step 2 |
| `reboot` | string | "1" | Reboot trigger |
| `factoryReset` | string | "1" | Factory-reset trigger |

- **Notes** (admin_backup): REBOOTS the device. Success shows 'Reboot the CM.' If the Restore response carried an 'id' field, this would become an 'update' with _method=PUT.
- **Notes** (admin_devreboot): Side effect: the device reboots and the session and connectivity drop. Success shows 'Reboot the CM.' with no polling or redirect. Failure shows 'Saving failed.'
- **Notes** (admin_devreboot): DESTRUCTIVE: restores defaults (Wi-Fi, admin password, etc.) and reboots. Success shows 'Reboot the CM.' A third variant {"restoreReset":"1","filename":...} is sent by admin_backup after a config restore.
- **Source:** js/admin_backup.js:67-72; js/admin_devreboot.js:22-38; js/admin_devreboot.js:39-53

<a id="ep-get-1-device-cm-sysinfo"></a>
#### `GET /1/Device/CM/SysInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): DOCSIS overview (CM provisioning/IP)
- **Request format** (status_docsis_wan): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `ntAccess` | string | Permitted/Denied/... | Network access | UI + live | "Permitted" |
| `ip` | array/JS literal |  | CM IP(s); eval()'d | UI + live | ‹redacted› |
| `subMask` | string |  | Subnet mask | UI + live | ‹redacted› |
| `gw` | string |  | CM gateway | UI + live | ‹redacted› |
| `lease` | string |  | DHCP lease time | UI + live | ‹redacted› |
| `macAddr` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Configname` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DsDataRate` | str |  | (not used by the web UI; observed in the live response) | live only | "472000000" |
| `UsDataRate` | str |  | (not used by the web UI; observed in the live response) | live only | "59000000" |
- **Source:** js/status_docsis_wan.js:8-11,122,131-141

<a id="ep-get-1-device-cm-usinfo"></a>
#### `GET /1/Device/CM/UsInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): Upstream SC-QAM channels
- **Request format** (status_docsis_wan): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Freq_List` | array |  | Wrapper key | UI code |  |
| `portId` | string |  | Port ID | UI + live | "1" |
| `frequency` | string |  | Hz | UI + live | "16510000" |
| `modulationType` | string |  | Modulation | UI + live | "64QAM" |
| `signalStrength` | string |  | dBmV | UI + live | "46.270" |
| `channelId` | string |  | '0' = none | UI + live | "1" |
| `bandwidth` | string |  | Channel width | UI + live | "6400000" |
| `Freq_List[].symbolrate` | int |  | (not used by the web UI; observed in the live response) | live only | 5120 |
| `Freq_List[].preEq[]` | int |  | (not used by the web UI; observed in the live response) | live only | 8 |
- **Source:** js/status_docsis_wan.js:20-24,123,157-162

<a id="ep-get-1-device-cm-usofdm"></a>
#### `GET /1/Device/CM/UsOfdm`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_docsis_wan](fizz-cusadmin-pages-and-help.md#page-status_docsis_wan) (Status > DOCSIS WAN (hidden on Fizz))

- **Purpose** (status_docsis_wan): DOCSIS 3.1 OFDMA upstream
- **Request format** (status_docsis_wan): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `OFDMAs_List` | array |  | Wrapper key | UI code |  |
| `uschindex` | string |  | Channel index | UI + live | "0" |
| `state` | string |  | State | UI + live | "OPERATE" |
| `digAtten` | string |  | Linear digital attenuation | UI + live | "0.2414" |
| `digAttenBo` | string |  | Digital attenuation | UI + live | "8.1867" |
| `channelBw` | string |  | BW (subcarriers*fft) | UI + live | "12.8000" |
| `repPower` | string |  | Reported power | UI + live | "53.7809" |
| `repPower1_6` | string |  | Reported power 1.6 MHz | UI + live | "44.7500" |
| `fftVal` | string |  | FFT size | UI + live | "2K" |
- **Source:** js/status_docsis_wan.js:32-36,125,164-169

<a id="ep-get-1-device-cm-version"></a>
#### `GET /1/Device/CM/Version`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js)), [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns) (Basic > DNS)

- **Purpose** (session): Model/deployment info; also works before login
- **Purpose** (basic_landns): Get vendorName, which decides whether an empty Domain Suffix is allowed.
- **Request format** (session): GET (sometimes with _=<random>)
- **Request format** (basic_landns): GET (Backbone fetch, cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `modelName` | string |  | e.g. CODA-4680-FIZ; used for the title and model checks | UI + live | ‹redacted› |
| `webType` | string |  | GUI variant (CHITA etc.) | UI + live | "CODA-4582-RES" |
| `vendorName` | string |  | Vendor ('CGO' special-cased in basic_landns) | UI + live | ‹redacted› |
| `ssidRepeat` | int/string |  | Global flag used by wireless pages | UI + live | ‹redacted› |
| `wifiChip` | string | 'qca', 'mtlk', ... | Wi-Fi chipset | UI + live | ‹redacted› |
| `DeploymentName` | string | VIDEOTRON* (Fizz), ROGERS, RETAIL, ... | ISP deployment | UI + live | ‹redacted› |
| `MeshEnable` | string | '0'\|'1' | Plume/OpenSync mesh | UI + live | "0" |
| `QRCodeURLIOS` | string |  | iOS app URL | UI + live | "" |
| `QRCodeURLAndroid` | string |  | Android app URL | UI + live | "" |
| `HitronCloudStatus` | any |  | Truthy shows the MyHitron+ QR codes | UI + live | true |
| `GuiStyle` | string | BLUE\|RED | Chita CSS theme | UI + live | "other" |
| `errMsg/redirectUrl` | string |  | If errMsg=='redirect' the browser navigates to redirectUrl | UI code |  |
| `deviceId` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SerialNum` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `HwVersion` | str |  | (not used by the web UI; observed in the live response) | live only | "2A" |
| `ApiVersion` | str |  | (not used by the web UI; observed in the live response) | live only | "1.12.1" |
| `SoftwareVersion` | str |  | (not used by the web UI; observed in the live response) | live only | "7.3.5.1.2b21" |
| `Model` | str |  | (not used by the web UI; observed in the live response) | live only | "CODA-4680-FIZ (2A)" |
| `ModelReport` | str |  | (not used by the web UI; observed in the live response) | live only | "CODA-4680-FIZ" |

- **Notes** (session): Called many times: login, index (x2), mainApp (once at start, and QRCodeList.fetch() for every main-menu HeadView init and render).
- **Notes** (basic_landns): Shared endpoint (mainApp also reads modelName, webType, DeploymentName and others from it).
- **Source:** login.html:103-261; index.html:29,67; js/mainApp.js:190-196,137,142,437-463; lib/jquery.hitronext.js:618 (Chita only); js/basic_landns.js:16; js/basic_landns.js:15-17, 269, 152

### DDNS
<a id="ep-get-1-device-ddns"></a>
#### `GET /1/Device/DDNS`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) (Advanced > DDNS)

- **Purpose** (basic_ddns): Read the DDNS client configuration.
- **Request format** (basic_ddns): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `ddnsOnOff` | string | ON \| OFF | Enabled | UI + live | ‹redacted› |
| `ddnsSrvProvider` | string | 0-13 | Provider index | UI + live | 1 |
| `ddnsUsername` | string |  | Username (escape()-encoded) | UI + live | "" |
| `ddnsPassword` | string |  | Password (escape()-encoded); returned to the browser | UI + live | "" |
| `ddnsToken` | string |  | DuckDNS token | UI + live | "" |
| `ddnsHostnames` | string |  | Host name | UI + live | "" |
| `ddnsUpdateInterval` | string |  | Forced update period (s) | UI + live | ‹redacted› |

- **Notes** (basic_ddns): Single object. Cancel re-fetches without the status check.
- **Source:** js/basic_ddns.js:4-7, 157-180

<a id="ep-post-1-device-ddns"></a>
#### `POST (_method=PUT) /1/Device/DDNS`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) (Advanced > DDNS)

- **Purpose** (basic_ddns): Save the DDNS configuration. When ON the gateway pushes an update to the provider.
- **Request format** (basic_ddns): model=<JSON DDNS object>&csrf=<token>&_method=PUT (save('id','1')). Every user-edited value is passed through JS escape() before it is stored in the model.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `ddnsOnOff` | string | ON \| OFF | Enable |
| `ddnsSrvProvider` | string | 1-3, 5-13 | Provider |
| `ddnsUsername` | string | <=63 chars raw | escape()-encoded username |
| `ddnsPassword` | string | <=63 chars raw | escape()-encoded password |
| `ddnsToken` | string | [\w-]+ | Token (DuckDNS) |
| `ddnsHostnames` | string | lowercase hostname | FQDN |
| `ddnsUpdateInterval` | string | 3600\|7200\|86400\|172800\|604800\|1209600\|2592000 | Seconds |
| `id` | string |  | '1' |

- **Notes** (basic_ddns): Checks before sending when ON: if ddnsSrvProvider=='14', token and host are required; otherwise username, password and host are required ('Please fill in the DDNS form !'). Client bug: DuckDNS is '13', so with DuckDNS selected the page still demands username and password. There is no error callback: on failure the Save button stays disabled.
- **Source:** js/basic_ddns.js:115-153

<a id="ep-get-1-device-ddns-status"></a>
#### `GET /1/Device/DDNS/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_ddns](fizz-cusadmin-pages-and-help.md#page-basic_ddns) (Advanced > DDNS)

- **Purpose** (basic_ddns): Result of the last DDNS update attempt.
- **Request format** (basic_ddns): $.getJSON (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Status` | string | '0' success \| '-1' settings rejected \| '-2' cannot reach DDNS server | Update result | UI + live | -2 |

- **Notes** (basic_ddns): Called once: 0 ms after the initial load if DDNS is ON, and 30000 ms after a successful save. No repeated polling.
- **Source:** js/basic_ddns.js:161-174

### DHCP
<a id="ep-get-1-device-dhcp-1"></a>
#### `GET /1/Device/DHCP/1`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000

- **Purpose** (live): Not read by the web UI with GET (the UI only writes here); probed live.

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `id` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `dhcpOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "ON" |
| `privateLanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `subMask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `leasetime` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpStarIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpEndIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `publicLanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `subPubMask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpPubOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `publeasetime` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpPubStarIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpPubEndIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `showPublicLan` | str |  | (not used by the web UI; observed in the live response) | live only | "false" |
| `modelName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

<a id="ep-post-1-device-dhcp-1"></a>
#### `POST (_method=PUT) /1/Device/DHCP/1`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup)

- **Purpose** (basic_lan): Save the private LAN IP, mask, DHCP on/off, lease and pool (and the Public LAN IP and mask).
- **Request format** (basic_lan): application/x-www-form-urlencoded: model=<JSON object>&csrf=<token>[&_method=PUT]. model = every attribute from GET /1/Device/DHCP/Lan with the user's edits, minus OtherLanIp (it is unset), plus 'flag'.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `privateLanIp` | string | IPv4; first octet 1-223, last 1-254; must not be in 192.168.254.x, 192.168.100.x, 192.168.220.x or 192.168.106.x (192.168.166.x on Chita builds) | New LAN IP |
| `subMask` | string | contiguous, not 0.0.0.0; the LAN IP's last octet must not be the network or broadcast host in that octet (checkLanAndSub) | LAN mask |
| `dhcpOnOff` | string | ON \| OFF | DHCP server |
| `leasetime` | string | 1800\|3600\|7200\|21600\|86400\|172800\|604800\|1209600\|315360000 (or the existing custom value) | Lease seconds |
| `dhcpStarIp` | string | in the LAN subnet; <= end; != LAN IP | Pool start |
| `dhcpEndIp` | string | in the LAN subnet; != LAN IP; the pool must not contain the LAN IP | Pool end |
| `publicLanIp,model.subPubMask` | string |  | Public LAN IP and mask (validated only when showPublicLan=='true') |
| `flag` | string | '1' if privateLanIp differs from the loaded value (the server is warned to wipe DHCP reservations and Port Forwarding/Triggering rules), else '0' | LAN-IP-changed marker |
| `(echoed)showPublicLan,dhcpPubOnOff,publeasetime,dhcpPubStarIp,dhcpPubEndIp,CmIpAddress,CmSubmask,WanIp,WanSubmask` | string |  | Sent back unchanged |

- **Notes** (basic_lan): The page checks these before sending, in order: no field error shown ('There are some unexcepted settings in webpage !'); something changed ('Nothing changed.'); the LAN subnet does not overlap the CM IP ('LAN IP address cannot be in the same subnet….'), the WAN IP ('...with WAN IP address.') or any OtherLanIp ('...with VLAN IP address.'); checkLanAndSub; checkDhcpRange codes -1 'Invalid DHCP IP range. Please check value.', -2 'DHCP start IP conflicts with gateway.', -3 'DHCP end IP conflicts with gateway.', -4 'LAN IP address conflicts with DHCP pool.', -5 'DHCP start IP isn't in LAN IP address subnet.', -6 'DHCP end IP isn't in LAN IP address subnet.'; reserved prefixes ('The IP address are reserved, please check.'); if the LAN IP is the last host and the start or end equals the first host, 'Reserved_Start' or 'Reserved_End' errors. Public LAN checks use hard-coded English messages. If the LAN IP changed, the user must accept a confirm, the page shows 'Saving changes to CM, CM will access the device….', and the reservation list in the UI is cleared. The page does not redirect to the new IP (that code is commented out). Success is any 2xx JSON reply.
- **Source:** js/basic_lan.js:596-795 (save at 774-794)

<a id="ep-get-1-device-dhcp-lan"></a>
#### `GET /1/Device/DHCP/Lan`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup), [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan) (hidden (Basic > WAN Setup)), [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) (hidden (intended: Wireless > IP Setting))

- **Purpose** (basic_lan): Load the private LAN and DHCP server settings, plus the CM/WAN/other-LAN subnets used for conflict checks.
- **Purpose** (basic_wan): Get the LAN, CM and other-LAN subnets for the WAN conflict check.
- **Purpose** (wireless_ipsetting): Main LAN/WAN/CM addressing for conflict checks.
- **Request format** (basic_lan): GET, no body. jQuery adds the cache-buster _=<timestamp>.
- **Request format** (basic_wan): GET (cache-buster _=).
- **Request format** (wireless_ipsetting): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `privateLanIp` | string | dotted quad | Gateway LAN IPv4 | UI + live | ‹redacted› |
| `subMask` | string |  | LAN subnet mask | UI + live | ‹redacted› |
| `dhcpOnOff` | string | ON \| OFF (template also checks 'Disabled') | LAN DHCP server state | UI + live | "ON" |
| `leasetime` | string | usually 1800,3600,7200,21600,86400,172800,604800,1209600,315360000 | Lease time in seconds | UI + live | ‹redacted› |
| `dhcpStarIp` | string |  | DHCP pool start | UI + live | ‹redacted› |
| `dhcpEndIp` | string |  | DHCP pool end | UI + live | ‹redacted› |
| `showPublicLan` | string | 'true' \| other | Whether to show the Public LAN section | UI + live | "false" |
| `publicLanIp` | string |  | Public LAN IP | UI + live | ‹redacted› |
| `subPubMask` | string |  | Public LAN mask | UI + live | ‹redacted› |
| `dhcpPubOnOff` | string | ON \| OFF | Public LAN DHCP state | UI + live | "OFF" |
| `publeasetime,dhcpPubStarIp,dhcpPubEndIp` | string |  | Public LAN DHCP lease and pool (not editable in this UI) | UI code |  |
| `CmIpAddress,CmSubmask` | string | '0.0.0.0' or '' = none | Cable-modem management IP and mask, used to reject LAN subnets that overlap them | UI code |  |
| `WanIp,WanSubmask` | string |  | WAN IPv4 and mask, used for the same conflict check | UI code |  |
| `OtherLanIp` | array of string | each 'a.b.c.d/prefix' | Other LAN/VLAN subnets | UI + live | ‹redacted› |
| `privateLanIp,subMask,CmIpAddress,CmSubmask,OtherLanIp[]` | string / array |  | See basic_lan | UI code |  |
| `EtherWan` | string |  | '0' = DOCSIS WAN (then CM subnet check applies) | UI + live | "0" |
| `CmIpAddress/CmSubmask` | string |  | cable modem IP/mask | UI code |  |
| `WanIp/WanSubmask` | string |  | WAN IP/mask | UI code |  |
| `publicLanIp/subPubMask` | string |  | public LAN IP/mask | UI code |  |
| `privateLanIp/subMask` | string |  | main LAN IP/mask | UI code |  |
| `id` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |
| `publeasetime` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpPubStarIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `dhcpPubEndIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `modelName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `CmIpAddress` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `CmSubmask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `WanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `WanSubmask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `MeshEnable` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |

- **Notes** (basic_lan): Response is a single JSON object. The collection has no listName, and the page reads models[0]. The cleared-on-success clone of this object is used to detect changes. The same endpoint is read by basic_wan.
- **Notes** (basic_wan): Read only on this page.
- **Notes** (wireless_ipsetting): Single object (models[0]); shared with Basic > LAN.
- **Source:** js/basic_lan.js:10-14, 796-807; js/basic_wan.js:13-15, 189-202; js/wireless_ipsetting.js:13-15, 243-254

<a id="ep-get-1-device-dhcp-reservation"></a>
#### `GET /1/Device/DHCP/Reservation`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup)

- **Purpose** (basic_lan): Load the DHCP reservation list.
- **Request format** (basic_lan): GET, no body (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `DHCPReserv_List` | array |  | Reservations (the collection listName; the bundled Backbone unwraps it) | UI + live | "(empty list)" |
| `DHCPReserv_List[].hostName` | string |  | Client name, URI-encoded (the page decodes it with decodeURIComponent) | UI code |  |
| `DHCPReserv_List[].ipAddr` | string |  | Reserved IPv4 | UI code |  |
| `DHCPReserv_List[].macAddr` | string |  | MAC (the page upper-cases it) | UI code |  |
| `DHCPReserv_List[].id` | string\|number |  | Index (the page removes it after loading) | UI code |  |
| `DHCPReservNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |

- **Notes** (basic_lan): Fetched on page load and on Cancel.
- **Source:** js/basic_lan.js:23-28, 808-819

<a id="ep-post-1-device-dhcp-reservation"></a>
#### `POST (_method=PUT) /1/Device/DHCP/Reservation`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup)

- **Purpose** (basic_lan): Replace the whole DHCP reservation table.
- **Request format** (basic_lan): application/x-www-form-urlencoded: model=<JSON ARRAY of every reservation>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with collection.sync('update').

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[].id` | number | 1..n | Sequential index assigned just before the send |
| `model[].hostName` | string | <=64 chars before escaping; unique (case-insensitive) | Client name, encoded with JS escape() (e.g. space=%20, non-ASCII=%uXXXX) |
| `model[].ipAddr` | string | checkIpInput; in the LAN subnet; inside the DHCP pool [dhcpStarIp..dhcpEndIp]; != LAN IP; unique; not used by a different connected host | Reserved IP |
| `model[].macAddr` | string | XX:XX:XX:XX:XX:XX hex; not all-0 or all-F; unique | Client MAC |
| `model[].renew` | string | '1' = new or edited; set to '0' on the client after success. Entries untouched since load carry whatever the GET returned. | Marks entries added or edited in this session |

- **Notes** (basic_lan): At most 64 entries. Manual Add blocks at >=64; Add from the DHCP table blocks only at >64 (off-by-one). Remove sends no request: the page unsets id and calls destroy() on a new model. If nothing changed: 'Nothing changed.'. The modal closes right after sending. Possible quirk: names are written with escape() but read with decodeURIComponent, so a non-ASCII name may not round-trip.
- **Source:** js/basic_lan.js:409-443 (sync at 426); add 875-920, 318-352; edit validation 206-288; remove 289-294

<a id="ep-get-1-device-dhcp-wifi"></a>
#### `GET /1/Device/DHCP/WIFI`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) (hidden (intended: Wireless > IP Setting))

- **Purpose** (wireless_ipsetting): Per-SSID LAN/DHCP settings.
- **Request format** (wireless_ipsetting): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `DHCP_List` | array |  | per-SSID LAN entries | UI code |  |
| `id` | string/int |  | SSID index (1 = primary, not shown) | UI + live | 2 |
| `privateLanIp` | string |  | gateway IP of that SSID LAN | UI + live | ‹redacted› |
| `subMask` | string |  | subnet mask | UI + live | ‹redacted› |
| `dhcpStarIp` | string |  | pool start | UI + live | ‹redacted› |
| `dhcpEndIp` | string |  | pool end | UI + live | ‹redacted› |
| `MeshEnable` | string |  | '1' = read-only | UI + live | "0" |
| `DHCPNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
| `DHCP_List[].dhcpOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "ON" |
| `DHCP_List[].leasetime` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].publicLanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].subPubMask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].dhcpPubOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `DHCP_List[].publeasetime` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].dhcpPubStarIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].dhcpPubEndIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DHCP_List[].showPublicLan` | str |  | (not used by the web UI; observed in the live response) | live only | "false" |
| `DHCP_List[].modelName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
- **Source:** js/wireless_ipsetting.js:6-11, 238-242

<a id="ep-post-1-device-dhcp-wifi"></a>
#### `POST (_method=PUT) /1/Device/DHCP/WIFI`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_ipsetting](fizz-cusadmin-pages-and-help.md#page-wireless_ipsetting) (hidden (intended: Wireless > IP Setting))

- **Purpose** (wireless_ipsetting): Save per-SSID LAN/DHCP settings.
- **Request format** (wireless_ipsetting): application/x-www-form-urlencoded: model=<JSON array>&csrf=<token>&_method=PUT (collection.sync('update'))

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(any)` | JSON |  | success/failure only |  |  |

- **Notes** (wireless_ipsetting): Pre-checks per entry: CM subnet conflict ('SSID VLAN IP address cannot be in the same….', only if EtherWan=='0'), WAN ('... with WAN IP address.'), public ('... with Public IP address.'), OtherLanIp and other entries ('... with other VLAN IP address.'), main LAN ('... with LAN IP address.'), DHCP range rules, reserved prefixes. Any visible field error -> 'There are some unexcepted settings in webpage !'. Changing LAN addressing likely restarts DHCP on those interfaces.
- **Source:** js/wireless_ipsetting.js:123-236

### DNS
<a id="ep-get-1-device-dns"></a>
#### `GET /1/Device/DNS`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns) (Basic > DNS), [basic_dns](fizz-cusadmin-pages-and-help.md#page-basic_dns) (hidden (alternate template for Basic > DNS))

- **Purpose** (basic_landns): Read the LAN DNS settings.
- **Purpose** (basic_dns): Read the DNS settings.
- **Request format** (basic_landns): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `lanDnsOnOff` | string | ON (Auto) \| OFF (Manual) | DNS source | UI + live | ‹redacted› |
| `landns1,landns2` | string |  | Manual IPv4 DNS servers | UI code |  |
| `lanDnsV6Obtain` | string | Auto \| Manual | IPv6 DNS source | UI + live | ‹redacted› |
| `landnsv6_1,landnsv6_2` | string |  | Manual IPv6 DNS servers | UI code |  |
| `dnsProxyOnOff` | string | ON \| OFF \| Unknow (not supported) | DNS proxy | UI + live | ‹redacted› |
| `domainSuffix` | string |  | Proxy domain suffix | UI + live | ‹redacted› |
| `domainEnable` | string | 'Disabled' or other | Whether the suffix is editable | UI + live | ‹redacted› |
| `proxyName1,proxyName2` | string |  | Proxy hostnames | UI code |  |
| `lanDnsOnOff,landns1,landns2,ipv6landns1,ipv6landns2,dnsProxyOnOff,domainSuffix,proxyName1,proxyName2` | string |  | See basic_landns. The template expects ipv6landns1/2 keys. | UI code |  |
| `landns1` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `landns2` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `proxyName1` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `proxyName2` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `landnsv6_1` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `landnsv6_2` | str |  | (not used by the web UI; observed in the live response) | live only | "" |

- **Notes** (basic_landns): Single object. Fetched on load, after a successful save, and on Cancel.
- **Notes** (basic_dns): The loaded dnsProxyOnOff is remembered as defaultProxy.
- **Source:** js/basic_landns.js:9-13, 277-286; js/basic_dns.js:5-9, 156-166

<a id="ep-post-1-device-dns"></a>
#### `POST (_method=PUT) /1/Device/DNS`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_landns](fizz-cusadmin-pages-and-help.md#page-basic_landns) (Basic > DNS), [basic_dns](fizz-cusadmin-pages-and-help.md#page-basic_dns) (hidden (alternate template for Basic > DNS))

- **Purpose** (basic_landns): Save the LAN DNS settings.
- **Purpose** (basic_dns): Save the DNS settings.
- **Request format** (basic_landns): application/x-www-form-urlencoded: model=<JSON DNS object>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with save('id','1').
- **Request format** (basic_dns): model=<JSON DNS object>&csrf=<token>&_method=PUT (save('id','1')).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `lanDnsOnOff` | string | ON \| OFF | Source |
| `landns1,model.landns2` | string | IPv4 or '' | IPv4 DNS |
| `lanDnsV6Obtain` | string | Auto \| Manual | IPv6 source |
| `landnsv6_1,model.landnsv6_2` | string | IPv6 or '' | IPv6 DNS |
| `dnsProxyOnOff` | string | ON \| OFF (forced OFF when lanDnsOnOff=OFF) | Proxy |
| `domainSuffix` | string | label.tld, <=63 chars | Suffix |
| `proxyName1,model.proxyName2` | string | [A-Za-z0-9_]{1,127} or '' | Proxy names |
| `domainEnable` | string |  | Echoed back |
| `id` | string |  | '1' |
| `domainSuffix,model.proxyName1,model.proxyName2` | string |  | Proxy naming |

- **Notes** (basic_landns): On error the alert shows the raw resp.responseText. Success re-fetches.
- **Notes** (basic_dns): The error alert shows resp.responseText. Success re-fetches.
- **Source:** js/basic_landns.js:287-324; js/basic_dns.js:167-194

### Diagnostics
<a id="ep-post-1-device-diagnostics-cancel"></a>
#### `POST (_method=PUT) /1/Device/Diagnostics/Cancel`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Abort the running ping/traceroute/speedtest
- **Request format** (admin_diag): model={"id":1}&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | number |  | Always 1 |

- **Notes** (admin_diag): The client clears the poll timer and the result area before sending
- **Source:** js/admin_diag.js:249-257, :264-291

<a id="ep-get-1-device-diagnostics-diaginfo"></a>
#### `GET /1/Device/Diagnostics/DiagInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Feature flags for the Diagnostics page
- **Request format** (admin_diag): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].gatewayOnOff` | string | ON\|OFF | 'ON' renders the Wi-Fi Site Survey block | UI + live | ‹redacted› |
| `[].speedTestOnOff` | string | ON\|OFF | 'ON' shows the SpeedTest button | UI + live | "OFF" |
| `[].opensyncState` | string | 'true'\|'false' | The survey block renders only when this is the string 'false' | UI + live | "false" |
- **Source:** js/admin_diag.js:16-19, :317-334

<a id="ep-post-1-device-diagnostics-ping"></a>
#### `POST (_method=PUT) /1/Device/Diagnostics/Ping`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Start a ping test
- **Request format** (admin_diag): POST form-urlencoded: model=<JSON>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. The model is created as {id:0} and then save('id',1) runs, so this is an 'update'. JSON: {"id":1,"inputIp":1,"TestIpAddress":"8.8.8.8"}

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | number | 1 | Always 1 |
| `inputIp` | number | 1 = IPv4 literal, 0 = domain name | Destination type |
| `TestIpAddress` | string |  | Destination IPv4 or domain (trimmed, scheme prefix stripped) |

- **Notes** (admin_diag): On success the client sets loopMax=20, immediately GETs /1/Device/Diagnostics/Ping, and after 400 ms starts $.updateResult, which GETs the same URL every 3000 ms. On error it shows 'Saving failed.' The Ping, Traceroute and SpeedTest buttons stay disabled during the run.
- **Source:** js/admin_diag.js:159-199, :264-291

<a id="ep-post-1-device-diagnostics-speedtest"></a>
#### `POST (_method=PUT) /1/Device/Diagnostics/Speedtest`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Start an iperf3 speed test
- **Request format** (admin_diag): model={"id":1,"inputIp":0|1,"TestIpAddress":"iperf3://<host> -t <secs> ..."}&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | number |  | Always 1 |
| `inputIp` | number | 1 = IPv4, 0 = domain | Type of the host part |
| `TestIpAddress` | string | Must start with 'iperf3://' and must not contain a backtick, ';', '&' or '"'. The host is the text between 'iperf3://' and the FIRST space, so a space after the host is required, and the host must be valid IPv4 or a lowercase domain. An optional ' -t <n> ' gives the duration in seconds and must be numeric and followed by a space. | The full iperf3 command string exactly as typed (trimmed) |

- **Notes** (admin_diag): Error text: 'Invalid parameters for SpeedTest !'. The poll budget is loopMax = t*2+10 polls (default t=10, so 30 polls) at 3 s intervals. If text is still empty when the budget runs out, the page shows 'SpeedTest was failed !'
- **Source:** js/admin_diag.js:204-248, :264-291

<a id="ep-post-1-device-diagnostics-traceroute"></a>
#### `POST (_method=PUT) /1/Device/Diagnostics/TraceRoute`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Start a traceroute
- **Request format** (admin_diag): Same as Ping: model={"id":1,"inputIp":0|1,"TestIpAddress":"<host>"}&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | number |  | Always 1 |
| `inputIp` | number |  | 1 = IPv4, 0 = domain |
| `TestIpAddress` | string |  | Destination |

- **Notes** (admin_diag): Results are polled exactly as for Ping, using GET /1/Device/Diagnostics/TraceRoute, with loopMax=20.
- **Source:** js/admin_diag.js:201-203, :264-291

<a id="ep-get-1-device-diagnostics-test"></a>
#### `GET /1/Device/Diagnostics/{test}`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Poll the output of the running or last test. {test} = Ping | TraceRoute | Speedtest, the same URL that was POSTed.
- **Request format** (admin_diag): GET /1/Device/Diagnostics/{test}?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].text` | string |  | Accumulated command output with \n line breaks. Ends with a line containing '=========Complete=========' when finished. Stays empty when the host is unresolved. | UI code |  |
| `[].DiagnosticsState` | string | Complete \| other | 'Complete' stops polling | UI code |  |
| `gatewayOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `speedTestOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `opensyncState` | str |  | (not used by the web UI; observed in the live response) | live only | "false" |

- **Notes** (admin_diag): Polling runs every 3000 ms. It stops when text contains '=========Complete=========' or DiagnosticsState=='Complete'. It also stops after loopMax polls if text is still '', showing 'Address does not exist.' (or 'SpeedTest was failed !' for a speed test). If text is non-empty but never completes, the client polls indefinitely. The GET is assumed to be a pure read of the result buffer.
- **Source:** js/admin_diag.js:28-59 ($.updateResult), :275-277, :99-114 (render)

### Firewall
<a id="ep-get-1-device-firewall-devicefilter"></a>
#### `GET /1/Device/Firewall/DeviceFilter`
**Kind:** read · **Read-safe:** yes · **Live:** ⚠️ errCode 001 (Invalid Paramters.)

- **Purpose** (live): Not read by the web UI with GET (the UI only writes here); probed live.

<a id="ep-post-1-device-firewall-devicefilter"></a>
#### `POST (_method=PUT) /1/Device/Firewall/DeviceFilter`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) (Security > Device Filter)

- **Purpose** (security_macfilter): Save the device-filter policy and the full managed list
- **Request format** (security_macfilter): model=<JSON>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. JSON: {"Type":"Block Listed","Rules_List":[{"hostName":"my%20pc","macAddr":"AA:BB:CC:DD:EE:FF","managed":"YES","blockAllTime":"YES","blockedWeekdays":"1111111","tacStartHour":"00","tacStartMin":"00","tacEndHour":"23","tacEndMin":"59","allowChange":true}],"id":1}

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `Type` | string | Allow All\|Allow Listed\|Block Listed | Policy (from blockType) |
| `Rules_List` | array |  | The COMPLETE managed list, always sent (may be []). Items have {hostName (escape()d), macAddr (upper-case), managed:'YES', blockAllTime, blockedWeekdays, tacStartHour, tacStartMin, tacEndHour, tacEndMin, allowChange}. |
| `id` | number |  | Always 1 |

- **Notes** (security_macfilter): Batch replace. Shows 'Nothing changed.' when neither Type nor the list changed. Removing an entry via managed=NO calls model.destroy() on a collection with no postUrl, which works only if items lack an 'id'.
- **Source:** js/security_macfilter.js:470-512

<a id="ep-get-1-device-firewall-devicefilter-rules"></a>
#### `GET /1/Device/Firewall/DeviceFilter/Rules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) (Security > Device Filter)

- **Purpose** (status_overview): Device (MAC) filter rules
- **Purpose** (security_macfilter): Read the managed device list
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (security_macfilter): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | Wrapper key | UI + live | "(empty list)" |
| `hostName` | string |  | Host name | UI code |  |
| `macAddr` | string |  | MAC address | UI code |  |
| `tacStartHour/tacStartMin/tacEndHour/tacEndMin` | string |  | Schedule | UI code |  |
| `blockedWeekdays` | string |  | 7 chars '0'/'1', Sunday..Saturday | UI code |  |
| `[].hostName` | string (JS-escape()d) |  | Device label | UI code |  |
| `[].macAddr` | string |  | MAC (the client upper-cases it) | UI code |  |
| `[].managed` | string |  | YES | UI code |  |
| `[].blockAllTime` | string | YES\|NO | All day/every day | UI code |  |
| `[].blockedWeekdays` | string |  | Sun..Sat bitmap | UI code |  |
| `[].tacStartHour/tacStartMin/tacEndHour/tacEndMin` | string |  | Daily window | UI code |  |
| `[].allowChange` | boolean |  | Whether the name and MAC are editable (client-side flag that round-trips) | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/status_overview.js:165-168,191,196-203; js/security_macfilter.js:30-41 (listName 'Rules_List'), :518-526

<a id="ep-get-1-device-firewall-devicefilter-type"></a>
#### `GET /1/Device/Firewall/DeviceFilter/Type`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) (Security > Device Filter)

- **Purpose** (status_overview): Device-filter mode
- **Purpose** (security_macfilter): Read the device-filter policy
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (security_macfilter): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `blockType` | string | 'Allow All' \| 'Allow Listed' \| other (shown as 'Block Listed') | Device filter policy | UI + live | "Allow All" |
| `[].blockType` | string | Allow All\|Allow Listed\|Block Listed | Policy | UI code |  |

- **Notes** (security_macfilter): Also read by Status > Overview (js/status_overview.js:181-183)
- **Source:** js/status_overview.js:181-184,193,204-206; js/security_macfilter.js:26-28, :527-531

<a id="ep-get-1-device-firewall-inbound"></a>
#### `GET /1/Device/Firewall/Inbound`
**Kind:** read · **Read-safe:** yes · **Live:** ⚠️ errCode 001 (Invalid Paramters.)

- **Purpose** (live): Not read by the web UI with GET (the UI only writes here); probed live.

<a id="ep-post-1-device-firewall-inbound"></a>
#### `POST (_method=PUT) /1/Device/Firewall/Inbound`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) (Security > IPv6 Inbound)

- **Purpose** (security_inbound): Save the IPv6 firewall flags and the full rule list in one request
- **Request format** (security_inbound): model=<JSON>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. JSON: {"IPv6FirewallOnOff":"ON","IPv6PingOnOff":"OFF","Rules_List":[{"appName":"HTTP","portStart":"80","portEnd":"80","protocol":"TCP","localOnOff":"Any","localIp":"","remoteOnOff":"Any","remoteIp":"","ruleOnOff":"ON"}],"id":1}

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `IPv6FirewallOnOff` | string | ON\|OFF | Firewall enable |
| `IPv6PingOnOff` | string | ON\|OFF | WAN ping |
| `Rules_List` | array |  | The COMPLETE rule list (always sent, may be []). Each item has {appName, portStart, portEnd, protocol, localOnOff, localIp, remoteOnOff, remoteIp, ruleOnOff} plus any extra attributes from the GET. |
| `id` | number |  | Always 1 |

- **Notes** (security_inbound): This is a batch replace of the whole list. Shows 'Nothing changed.' if neither the flags nor the rules changed. Rule removal (js:528-543) calls model.destroy(), and RulesInfoList has no postUrl or urlRoot. If fetched rules carry an 'id' attribute, Backbone would try to sync DELETE and throw urlError, so removal would fail. Without an id the removal is local only. It then hits a ReferenceError on the undefined 'rulesClonelist' (cookie bookkeeping only).
- **Source:** js/security_inbound.js:598-641

<a id="ep-get-1-device-firewall-inbound-rules"></a>
#### `GET /1/Device/Firewall/Inbound/Rules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) (Security > IPv6 Inbound)

- **Purpose** (security_inbound): Read the IPv6 inbound allow rules
- **Request format** (security_inbound): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].appName` | string |  | Rule name | UI code |  |
| `[].portStart/[].portEnd` | string\|number |  | Port range | UI code |  |
| `[].protocol` | string | UDP\|TCP\|BOTH | Protocol | UI code |  |
| `[].localOnOff/[].remoteOnOff` | string | Any\|Specific | Address match mode | UI code |  |
| `[].localIp/[].remoteIp` | string |  | IPv6[/prefix]. The client upper-cases it after fetch. | UI code |  |
| `[].ruleOnOff` | string | ON\|OFF | Rule enabled | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `Inbond_List[]` | str |  | (not used by the web UI; observed in the live response) | live only | "(empty list)" |
- **Source:** js/security_inbound.js:23-27 (listName 'Inbond_List' [sic]), :652-661

<a id="ep-get-1-device-firewall-inbound-status"></a>
#### `GET /1/Device/Firewall/Inbound/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_inbound](fizz-cusadmin-pages-and-help.md#page-security_inbound) (Security > IPv6 Inbound)

- **Purpose** (security_inbound): Read the IPv6 firewall global flags
- **Request format** (security_inbound): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].IPv6FirewallOnOff` | string | ON\|OFF | IPv6 inbound firewall enable | UI + live | ‹redacted› |
| `[].IPv6PingOnOff` | string | ON\|OFF | Allow ICMPv6 echo from WAN | UI + live | ‹redacted› |
| `[].IPv6LanIp` | string |  | Gateway LAN IPv6. Used to reject localIp equal to it. | UI + live | "" |
- **Source:** js/security_inbound.js:18-21, :647-651

<a id="ep-get-1-device-firewall-keywordfilter-rules"></a>
#### `GET /1/Device/Firewall/KeywordFilter/Rules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) (hidden (no template on this firmware; dict label Menu_Security_Kwd = 'Security > Keyword Filter'))

- **Purpose** (security_keyword): Keyword/URL block rules
- **Request format** (security_keyword): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].kwdName` | string |  | Keyword or URL fragment | UI code |  |
| `[].tacStartHour/tacStartMin/tacEndHour/tacEndMin` | string |  | Daily block window | UI code |  |
| `[].blockedWeekdays` | string |  | Sun..Sat bitmap, '1'=blocked | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `FilterRules_List[]` | str |  | (not used by the web UI; observed in the live response) | live only | "(empty list)" |

- **Notes** (security_keyword): Commented-out reference only
- **Source:** js/status_overview.js:209-212 (commented out, listName 'FilterRules_List'); status_overview.html kwdlist-item-template (commented)

<a id="ep-get-1-device-firewall-keywordfilter-status"></a>
#### `GET /1/Device/Firewall/KeywordFilter/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) (hidden (no template on this firmware; dict label Menu_Security_Kwd = 'Security > Keyword Filter'))

- **Purpose** (security_keyword): Keyword filter master status
- **Request format** (security_keyword): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].kwdfilter` | string | ON\|OFF (assumed) | Keyword filter enabled | UI + live | "OFF" |
| `privateLanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `subMask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

- **Notes** (security_keyword): Referenced only in commented-out code, so it may not be implemented on this firmware
- **Source:** js/status_overview.js:214-216 (commented out); status_overview.html blockenable-template (commented)

<a id="ep-get-1-device-firewall-keywordfilter-trustrules"></a>
#### `GET /1/Device/Firewall/KeywordFilter/TrustRules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_keyword](fizz-cusadmin-pages-and-help.md#page-security_keyword) (hidden (no template on this firmware; dict label Menu_Security_Kwd = 'Security > Keyword Filter'))

- **Purpose** (security_keyword): Hosts exempt from keyword filtering
- **Request format** (security_keyword): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].hostname` | string |  | Device name | UI code |  |
| `[].trustIp` | string |  | Trusted IPv4 | UI code |  |
| `[].btnStatus` | string | Enabled\|Disabled | Entry enabled | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `TrustRules_List[]` | str |  | (not used by the web UI; observed in the live response) | live only | "(empty list)" |

- **Notes** (security_keyword): Commented-out reference only. No write endpoint appears anywhere in this UI. By analogy with ServiceFilter it would be POST /1/Device/Firewall/KeywordFilter with _method=PUT, model={enable, FilterRules_List, TrustRules_List, id:1}, but that is unverified.
- **Source:** js/status_overview.js:218-221 (commented out, listName 'TrustRules_List'); status_overview.html trustkey-template (commented)

<a id="ep-get-1-device-firewall-level"></a>
#### `GET /1/Device/Firewall/Level`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_firewall](fizz-cusadmin-pages-and-help.md#page-security_firewall) (Security > Firewall)

- **Purpose** (security_firewall): Read the firewall level settings (one object per IP mode)
- **Request format** (security_firewall): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].mode` | string | IPv4\|IPv6 | IP family of this entry | UI + live | "IPv4" |
| `[].securityLevel` | string | Maximum\|Typical\|Minimum\|Custom | Level | UI + live | "Minimum" |
| `[].customFirewall` | string | ON\|OFF | Custom: entire firewall | UI + live | "OFF" |
| `[].customHttp/customIcmp/customP2P/customIdent` | string | Allow\|Deny | Custom per-service policy | UI code |  |
| `[].extPingEnable` | string | Allow\|Deny | Ping from WAN | UI + live | "Allow" |
| `[].fw_status` | string | Enable\|... | Rogers-only firewall status | UI + live | "Enable" |
| `customHttp` | str |  | (not used by the web UI; observed in the live response) | live only | "Deny" |
| `customIcmp` | str |  | (not used by the web UI; observed in the live response) | live only | "Deny" |
| `customP2P` | str |  | (not used by the web UI; observed in the live response) | live only | "Deny" |
| `customIdent` | str |  | (not used by the web UI; observed in the live response) | live only | "Deny" |
- **Source:** js/security_firewall.js:4-7, :118-123, :75-88

<a id="ep-post-1-device-firewall-level"></a>
#### `POST (_method=PUT) /1/Device/Firewall/Level`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_firewall](fizz-cusadmin-pages-and-help.md#page-security_firewall) (Security > Firewall)

- **Purpose** (security_firewall): Save the firewall level
- **Request format** (security_firewall): model=<JSON of models[0] only: {mode, securityLevel, customFirewall, customHttp, customIcmp, customP2P, customIdent, extPingEnable, ..., "id":"1"}>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `securityLevel` | string | Maximum\|Typical\|Minimum\|Custom | Level |
| `customFirewall` | string | ON\|OFF | Custom entire firewall |
| `customHttp/customIcmp/customP2P/customIdent` | string | Allow\|Deny | Custom per-service |
| `extPingEnable` | string | Allow\|Deny | Ping from WAN |
| `mode(+otherGETattrs)` | string |  | Echoed |
| `id` | string |  | Always "1" |

- **Notes** (security_firewall): Only the FIRST collection element is posted. If the GET returns both IPv4 and IPv6 entries, edits made on the second tab are never sent, which looks like a client bug. Shows 'Nothing changed.' when nothing was modified.
- **Source:** js/security_firewall.js:94-114 (fwInfoList.models[0].save('id','1'))

<a id="ep-get-1-device-firewall-logs"></a>
#### `GET /1/Device/Firewall/Logs`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_log](fizz-cusadmin-pages-and-help.md#page-security_log) (hidden (intended Security > Logs))

- **Purpose** (security_log): Read the firewall event log
- **Request format** (security_log): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].index` | string\|number |  | Row number | UI + live | 1 |
| `[].event` | string |  | Event text | UI + live | ‹redacted› |
| `LogNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
- **Source:** js/security_log.js:4-9 (listName 'Log_List'), :28, :46; security_log.html:36-39

<a id="ep-post-1-device-firewall-logs"></a>
#### `POST (_method=PUT) /1/Device/Firewall/Logs`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_log](fizz-cusadmin-pages-and-help.md#page-security_log) (hidden (intended Security > Logs))

- **Purpose** (security_log): Clear the firewall log
- **Request format** (security_log): model=<JSON array of the loaded log entries, possibly []>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

- **Notes** (security_log): Re-fetches the log on success
- **Source:** js/security_log.js:48-55 (logInfoList.sync('update', logInfoList))

<a id="ep-get-1-device-firewall-servicefilter"></a>
#### `GET /1/Device/Firewall/ServiceFilter`
**Kind:** read · **Read-safe:** yes · **Live:** ⚠️ errCode 001 (Invalid Paramters.)

- **Purpose** (live): Not read by the web UI with GET (the UI only writes here); probed live.

<a id="ep-post-1-device-firewall-servicefilter"></a>
#### `POST (_method=PUT) /1/Device/Firewall/ServiceFilter`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) (Security > Port Blocking)

- **Purpose** (security_servicefilter): Save the switch, rules and trusted list in one request
- **Request format** (security_servicefilter): model=<JSON>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. JSON: {"enable":"ON",["FilterRules_List":[...] only if the rules changed],["TrustRules_List":[...] only if the trusted list changed],"id":1}

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `enable` | string | ON\|OFF | Master switch (copied from allRulesOnOff). Always sent. |
| `FilterRules_List` | array |  | The FULL rule list, included only when it differs from the fetched copy. Each item has {appName, protocol, port_start, port_end, managed, blockAllTime, blockedWeekdays, tacStartHour, tacStartMin, tacEndHour, tacEndMin}. |
| `TrustRules_List` | array |  | The FULL trusted list, included only when changed. Each item has {hostname, trustIp, btnStatus}. |
| `id` | number |  | Always 1 |

- **Notes** (security_servicefilter): Omitting a list key presumably leaves it untouched on the server. An empty array clears it. Remove buttons call model.destroy() (js:333-340, :484-491) on collections that have no postUrl or urlRoot. This works only if items have no 'id'; otherwise Backbone throws urlError (see openQuestions).
- **Source:** js/security_servicefilter.js:558-621

<a id="ep-get-1-device-firewall-servicefilter-rules"></a>
#### `GET /1/Device/Firewall/ServiceFilter/Rules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) (Security > Port Blocking)

- **Purpose** (status_overview): Service-filter (port-blocking) rules
- **Purpose** (security_servicefilter): Read the port-blocking rules
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (security_servicefilter): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `FilterRules_List` | array |  | Wrapper key | UI + live | "(empty list)" |
| `appName` | string |  | Rule/host name | UI code |  |
| `protocol` | string | '1' TCP, '2' UDP, '3' TCP/UDP | Protocol | UI code |  |
| `port_start` | string/int |  | Start port | UI code |  |
| `port_end` | string/int |  | End port | UI code |  |
| `tacStartHour` | string |  | Schedule start hour | UI code |  |
| `tacStartMin` | string |  | Schedule start minute | UI code |  |
| `tacEndHour` | string |  | Schedule end hour | UI code |  |
| `tacEndMin` | string |  | Schedule end minute | UI code |  |
| `blockedWeekdays` | string |  | 7 chars '0'/'1', Sunday..Saturday | UI code |  |
| `[].appName` | string |  | Rule name | UI code |  |
| `[].protocol` | string | 1=TCP, 2=UDP, 3=TCP/UDP | Protocol | UI code |  |
| `[].port_start/[].port_end` | string\|number |  | Blocked destination port range | UI code |  |
| `[].managed` | string | Enabled\|Disabled | Rule enabled | UI code |  |
| `[].blockAllTime` | string | YES\|NO | All day/every day | UI code |  |
| `[].blockedWeekdays` | string |  | Sun..Sat bitmap ('1'=blocked) | UI code |  |
| `[].tacStartHour/tacStartMin/tacEndHour/tacEndMin` | string |  | Daily block window | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/status_overview.js:92-95,138,143-150; js/security_servicefilter.js:42-46 (listName 'FilterRules_List'), :629-633

<a id="ep-get-1-device-firewall-servicefilter-status"></a>
#### `GET /1/Device/Firewall/ServiceFilter/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) (Security > Port Blocking)

- **Purpose** (status_overview): Global on/off state of Service Filter (Port Blocking)
- **Purpose** (security_servicefilter): Read the port-blocking master switch and the LAN subnet
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (security_servicefilter): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `allRulesOnOff` | string | ON\|OFF | Service filter enabled | UI + live | "OFF" |
| `[].allRulesOnOff` | string | ON\|OFF | Filter enabled | UI code |  |
| `[].privateLanIp` | string |  | Gateway LAN IPv4 (trusted-IP validation) | UI + live | ‹redacted› |
| `[].subMask` | string |  | LAN netmask (trusted-IP validation) | UI + live | ‹redacted› |

- **Notes** (status_overview): models[0] is used
- **Notes** (security_servicefilter): The Status > Overview page also reads this (js/status_overview.js:88-90)
- **Source:** js/status_overview.js:88-90,139,159-161; js/security_servicefilter.js:37-40, :624-628, :400-405

<a id="ep-get-1-device-firewall-servicefilter-trustrules"></a>
#### `GET /1/Device/Firewall/ServiceFilter/TrustRules`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [security_servicefilter](fizz-cusadmin-pages-and-help.md#page-security_servicefilter) (Security > Port Blocking)

- **Purpose** (status_overview): Service-filter trusted PCs
- **Purpose** (security_servicefilter): Read the trusted (exempt) PCs
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (security_servicefilter): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `TrustRules_List` | array |  | Wrapper key | UI + live | "(empty list)" |
| `hostname` | string |  | Device name | UI code |  |
| `trustIp` | string |  | Trusted IP | UI code |  |
| `btnStatus` | string | 'Enabled' \| other | Enabled flag | UI code |  |
| `[].hostname` | string |  | Label | UI code |  |
| `[].trustIp` | string |  | Trusted LAN IPv4 | UI code |  |
| `[].btnStatus` | string | Enabled\|Disabled | Entry enabled | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/status_overview.js:96-99,140,151-158; js/security_servicefilter.js:48-52 (listName 'TrustRules_List'), :634-638

<a id="ep-get-1-device-firewall-vpn"></a>
#### `GET /1/Device/Firewall/VPN`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [security_vpnpt](fizz-cusadmin-pages-and-help.md#page-security_vpnpt) (Security > VPN Passthrough)

- **Purpose** (security_vpnpt): Read the VPN passthrough flags
- **Request format** (security_vpnpt): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].vpnIpsecOnOff` | string | ON\|OFF | IPSec passthrough | UI + live | ‹redacted› |
| `[].vpnPptpOnOff` | string | ON\|OFF | PPTP passthrough | UI + live | "OFF" |
| `[].vpnL2tpOnOff` | string | ON\|OFF | L2TP passthrough | UI + live | "ON" |
- **Source:** js/security_vpnpt.js:4-8, :81-89

<a id="ep-post-1-device-firewall-vpn"></a>
#### `POST (_method=PUT) /1/Device/Firewall/VPN`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_vpnpt](fizz-cusadmin-pages-and-help.md#page-security_vpnpt) (Security > VPN Passthrough)

- **Purpose** (security_vpnpt): Save the VPN passthrough flags
- **Request format** (security_vpnpt): model={"vpnIpsecOnOff":"ON","vpnPptpOnOff":"ON","vpnL2tpOnOff":"ON",...,"id":"1"}&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `vpnIpsecOnOff/vpnPptpOnOff/vpnL2tpOnOff` | string | ON\|OFF | Passthrough flags |
| `id` | string |  | Always "1" |

- **Notes** (security_vpnpt): Shows 'Nothing changed.' when nothing was modified
- **Source:** js/security_vpnpt.js:57-77

### Hosts
<a id="ep-get-1-device-hosts"></a>
#### `GET /1/Device/Hosts`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless), [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) (Wireless > Access Control), [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (status_wireless): LAN host table, used to map client MAC to host name
- **Purpose** (wireless_access): Connected LAN/WLAN hosts (for picking devices).
- **Purpose** (wireless_advanced): Resolve station MACs to host names.
- **Request format** (status_wireless): $.getJSON('/1/Device/Hosts?_=' + Math.random())
- **Request format** (wireless_access): GET (on 'Show'/'Refresh', or automatically the first time 'Add Managed Device' is clicked)
- **Request format** (wireless_advanced): $.getJSON('/1/Device/Hosts?_=' + Math.random()) (+ jQuery's own _= due to ajaxSetup cache:false); no csrf

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Hosts_List` | array |  | Known hosts | UI code |  |
| `Hosts_List[].macAddr` | string |  | MAC (compared case-insensitively) | UI + live | ‹redacted› |
| `Hosts_List[].hostName` | string |  | Host name | UI + live | ‹redacted› |
| `hostName` | string |  | escape()-encoded name | UI code |  |
| `ip` | string |  | IP address | UI + live | ‹redacted› |
| `macAddr` | string |  | MAC | UI code |  |
| `addressSource` | string |  | shown as 'Type' (e.g. DHCP/static) | UI + live | ‹redacted› |
| `connectType` | string |  | interface; rows kept only if it contains 'WiFi' | UI + live | "Ethernet" |
| `comnum` | int |  | row grouping for multi-IP hosts (server-provided) | UI + live | 2 |
| `Hosts_List[].macAddr/hostName` | string |  | MAC and host name | UI code |  |
| `HostNumberOfEntries` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `timestamp` | str |  | (not used by the web UI; observed in the live response) | live only | "1796428243" |
| `Hosts_List[].appEnable` | str |  | (not used by the web UI; observed in the live response) | live only | "TRUE" |
| `Hosts_List[].action` | str |  | (not used by the web UI; observed in the live response) | live only | "Resume" |
| `Hosts_List[].isExtender` | str |  | (not used by the web UI; observed in the live response) | live only | "FALSE" |
| `Hosts_List[].status` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |
| `Hosts_List[].hostNum` | int |  | (not used by the web UI; observed in the live response) | live only | 22 |

- **Notes** (status_wireless): Called only when the Client list has more than 0 entries. Owned by other pages (basic_lan etc.).
- **Notes** (wireless_access): Progress bar shown ~5 s style animation while loading.
- **Notes** (wireless_advanced): Bypasses Backbone, so no session-timeout redirect handling.
- **Source:** js/status_wireless.js:139-157; js/wireless_access.js:33-36, 322-399; js/wireless_advanced.js:486-508

<a id="ep-post-1-device-hosts-pause"></a>
#### `POST (_method=PUT) /1/Device/Hosts/Pause`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup)

- **Purpose** (basic_lan): Pause or resume Internet access for one connected device (parental pause).
- **Request format** (basic_lan): application/x-www-form-urlencoded: model=<JSON of that host object>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with model.save('id','1').

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `action` | string | 'Pause' \| 'Resume' | Requested state |
| `id` | string |  | Always '1' (set by save) |
| `macAddr/ip/hostName/...` | string |  | Every other attribute of the host row from GET /1/Device/Hosts/{start} is echoed back (hostName, ip, macAddr, addressSource, connectType, status, comnum, appEnable, isExtender, hostNum, ...) |

- **Notes** (basic_lan): Sent immediately when the user clicks the non-selected Online/Pause button. No Save is needed. Shows 'Saving changes, please wait...' and then 'Your changes have been saved.' or 'Saving failed.'. Unreachable code (the template block is inside if(0)) would also post renew='1' here as a lease renew, after confirm 'All Connected devices will be disconnected and come back…?' or the Wireless variant.
- **Source:** js/basic_lan.js:16-21, 165-187 (save at 175); dead renew 146-164

<a id="ep-get-1-device-hosts-start"></a>
#### `GET /1/Device/Hosts/{start}`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [basic_lan](fizz-cusadmin-pages-and-help.md#page-basic_lan) (Basic > LAN Setup), [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz) (Basic > DMZ), [security_macfilter](fizz-cusadmin-pages-and-help.md#page-security_macfilter) (Security > Device Filter)

- **Purpose** (basic_lan): One page (10 entries) of connected devices, for the Connected Devices table and the 'Clients from DHCP Tables' list.
- **Purpose** (basic_dmz): Connected-devices list for choosing the DMZ host.
- **Purpose** (security_macfilter): Page through the connected LAN hosts (10 per page)
- **Request format** (basic_lan): GET, no body. {start} = 1-based index of the first host: 1, 11, 21, ... The << < > >> buttons compute it (End = floor(hostNum/10)*10+1). Cache-buster _=.
- **Request format** (basic_dmz): GET; {start} = 1, 11, 21, ... (10 per page).
- **Request format** (security_macfilter): GET /1/Device/Hosts/{start}?_=<ts>. {start} is a 1-based row index: 1, 11, 21, ... (<< = 1; < = start-10, minimum 1; > = start+10 if <= hostNum; >> = floor(hostNum/10)*10+1).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `{start}` | integer path segment | 1, 11, 21, ... | First host index of the page |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Hosts_List` | array |  | Hosts (listName, unwrapped by the bundled Backbone) |  |  |
| `Hosts_List[].hostName` | string |  | Host name |  |  |
| `Hosts_List[].ip` | string |  | IPv4 or IPv6 (contains ':') |  |  |
| `Hosts_List[].macAddr` | string |  | MAC |  |  |
| `Hosts_List[].addressSource` | string |  | Shown in the 'Type' column (e.g. DHCP/static) |  |  |
| `Hosts_List[].connectType` | string |  | Shown in the 'Interface' column |  |  |
| `Hosts_List[].status` | string | '1' = Active, otherwise Inactive | Activity |  |  |
| `Hosts_List[].comnum` | string\|number | 0 \| 1 \| >1 | Row-merge count for hosts with several addresses |  |  |
| `Hosts_List[].appEnable` | string | 'TRUE' \| other | Whether the pause feature is available |  |  |
| `Hosts_List[].isExtender` | string | 'TRUE' \| 'FALSE' | Whether the device is a mesh extender (no pause buttons) |  |  |
| `Hosts_List[].action` | string | 'Resume' (online) \| 'Pause' | Current pause state |  |  |
| `Hosts_List[].hostNum` | string\|number |  | Total number of hosts (used for paging) |  |  |
| `Hosts_List[].interface` | string |  | Read only by the unreachable renew code ('Wireless') |  |  |
| `Hosts_List[]` | array |  | hostName, ip, macAddr, addressSource, connectType, status ('1'=Active), hostNum (total) |  |  |
| `[].hostName` | string (escape()d) |  | Host name |  |  |
| `[].ip` | string |  | IP address |  |  |
| `[].macAddr` | string |  | MAC |  |  |
| `[].addressSource` | string |  | Shown as 'Type' (e.g. DHCP/Static) |  |  |
| `[].connectType` | string |  | Shown as 'Interface' |  |  |
| `[].status` | string |  | '1' = Active, otherwise Inactive |  |  |
| `[].comnum` | number |  | Rowspan grouping for one MAC with several IPs (0 = continuation row, hidden cells) |  |  |
| `[].hostNum` | number |  | Total number of hosts, used for paging |  |  |

- **Notes** (basic_lan): The collection's base url /1/Device/Hosts (no suffix) is always overwritten before a fetch on this page. Other pages call GET /1/Device/Hosts, which returns {Hosts_List:[...]}. The 'Clients from DHCP Tables' view skips entries whose ip contains ':'.
- **Notes** (basic_dmz): The page assigns id = row index on the client. The list loads the first time the modal opens if empty, and again on Refresh or paging.
- **Source:** js/basic_lan.js:16-21, 444-531, 545-592; js/basic_dmz.js:110-163; js/security_macfilter.js:43-46 (listName 'Hosts_List'), :380-448; security_macfilter.html:162-196

### IpPass
<a id="ep-get-1-device-ippass"></a>
#### `GET /1/Device/IpPass`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_ippass](fizz-cusadmin-pages-and-help.md#page-admin_ippass) (Admin > IP Passthrough)

- **Purpose** (admin_ippass): Read the IP passthrough config
- **Request format** (admin_ippass): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].ippassEnable` | string | ON\|OFF | Feature enable | UI + live | ‹redacted› |
| `[].ippassMode` | string | port\|mac\|'' | Mode | UI + live | ‹redacted› |
| `[].ippassPort` | string | '0;1;0;0' (empty when unused) | Per-port flags | UI + live | ‹redacted› |
| `[].ippassMac` | string | 'AA:BB:CC:DD:EE:FF;...' or '' | MAC list | UI + live | "" |
| `[].wanMode` | string | docsis_mode \| ether_wan_mode | WAN type | UI + live | "docsis_mode" |
- **Source:** js/admin_ippass.js:4-8, :176-180, :224

<a id="ep-post-1-device-ippass"></a>
#### `POST (_method=PUT) /1/Device/IpPass`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_ippass](fizz-cusadmin-pages-and-help.md#page-admin_ippass) (Admin > IP Passthrough)

> ⚠️ IP Passthrough — the target device loses access to the GUI

- **Purpose** (admin_ippass): Save the IP passthrough config
- **Request format** (admin_ippass): model=<JSON {ippassEnable, ippassMode, ippassPort, ippassMac, wanMode, ...other GET attrs, id:"1"}>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `ippassEnable` | string | ON\|OFF | Enable |
| `ippassMode` | string | port\|mac\|'' | Mode. Forced to '' when Enable is OFF. |
| `ippassPort` | string | 'a;b;c;d' with 0/1 | Port flags. Forced to '' when OFF or in mac mode. |
| `ippassMac` | string | ';'-joined, maximum 10 | MAC list. Forced to '' when OFF or in port mode. |
| `wanMode` | string |  | Echoed from GET |
| `id` | string |  | Always "1" |

- **Notes** (admin_ippass): On error the page shows 'Saving Setting failed: ' + raw responseText. Shows 'Nothing changed.' when nothing was modified.
- **Source:** js/admin_ippass.js:189-222

### MTA
<a id="ep-get-1-device-mta-calllog-line"></a>
#### `GET /1/Device/MTA/CallLog/{line}`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [mta_calllog](fizz-cusadmin-pages-and-help.md#page-mta_calllog) (hidden (intended: MTA > Call Log))

- **Purpose** (mta_calllog): Call log of voice line {line}.
- **Request format** (mta_calllog): GET; called for {line}=1 then {line}=2

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `CallLog_List` | array |  | log rows | UI + live | "(empty list)" |
| `index` | string/int |  | row index | UI code |  |
| `description` | string |  | call log text (inserted unescaped as HTML) | UI code |  |
| `lineNo` | string/int | 1 \| 2 | which table the row goes into | UI code |  |
| `CallLogNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | UI + live | 0 |
- **Source:** js/mta_calllog.js:6-10, 29-31

<a id="ep-get-1-device-mta-dhcpinfo"></a>
#### `GET /1/Device/MTA/DhcpInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [mta_dhcp](fizz-cusadmin-pages-and-help.md#page-mta_dhcp) (hidden (intended: MTA > DHCP))

- **Purpose** (mta_dhcp): MTA DHCP lease details.
- **Request format** (mta_dhcp): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `mtaMacAddr` | string |  | MTA MAC | UI + live | ‹redacted› |
| `mtaIpAddr` | string |  | MTA IP | UI + live | ‹redacted› |
| `mtaSubmask` | string |  | subnet mask | UI + live | ‹redacted› |
| `mtaFQDN` | string |  | MTA FQDN | UI + live | "" |
| `mtaGw` | string |  | gateway | UI + live | ‹redacted› |
| `mtaPriDns/mtaSecDns` | string |  | DNS servers | UI code |  |
| `mtaLeaseT` | string |  | lease time | UI + live | ‹redacted› |
| `mtaSnmp` | string |  | option 122 sub-option 3 SNMP entity | UI + live | "" |
| `mtaKr` | string |  | option 122 sub-option 6 Kerberos realm | UI + live | "." |
| `mtaProvT` | string |  | option 122 sub-option 8 provisioning timer | UI + live | "10" |
| `mtaPriDns` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `mtaSecDns` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

- **Notes** (mta_dhcp): Single object.
- **Source:** js/mta_dhcp.js:8-11, 31; mta_dhcp.html:18-72

<a id="ep-get-1-device-mta-dynamicserviceflow"></a>
#### `GET /1/Device/MTA/DynamicServiceFlow`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [mta_serviceflow](fizz-cusadmin-pages-and-help.md#page-mta_serviceflow) (hidden (intended: MTA > Service Flow))

- **Purpose** (mta_serviceflow): Dynamic (call-time) voice service flows.
- **Request format** (mta_serviceflow): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `SF_List[](samekeysasServiceFlow)` | array |  | dynamic flows, flag normally 2 | UI + live | "(empty list)" |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/mta_serviceflow.js:30-31

<a id="ep-get-1-device-mta-serviceflow"></a>
#### `GET /1/Device/MTA/ServiceFlow`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [mta_serviceflow](fizz-cusadmin-pages-and-help.md#page-mta_serviceflow) (hidden (intended: MTA > Service Flow))

- **Purpose** (mta_serviceflow): Provisioned voice service flows.
- **Request format** (mta_serviceflow): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `SF_List` | array |  | service flows | UI code |  |
| `flag` | string/int | 1 (static) \| 2 (dynamic) | target table (#serviceflow<flag>) | UI + live | 1 |
| `Index,SFID,Direction,ScheduleType,NomGrantInterval,UnsolicitGrantSize,TolGrantJitter,NomPollInterval,MinReservedPkt,MaxTrafficRate,MinReservedRate,MaxTrafficBurst` | string |  | DOCSIS service-flow QoS parameters | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 4 |
| `SF_List[].Index` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |
| `SF_List[].SFID` | str |  | (not used by the web UI; observed in the live response) | live only | "14565393" |
| `SF_List[].Direction` | str |  | (not used by the web UI; observed in the live response) | live only | "upstream" |
| `SF_List[].ScheduleType` | str |  | (not used by the web UI; observed in the live response) | live only | "2" |
| `SF_List[].NomGrantInterval` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `SF_List[].UnsolicitGrantSize` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `SF_List[].TolGrantJitter` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `SF_List[].NomPollInterval` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `SF_List[].MinReservedPkt` | str |  | (not used by the web UI; observed in the live response) | live only | "64" |
| `SF_List[].MaxTrafficRate` | str |  | (not used by the web UI; observed in the live response) | live only | "59000000" |
| `SF_List[].MinReservedRate` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `SF_List[].MaxTrafficBurst` | str |  | (not used by the web UI; observed in the live response) | live only | "32768" |
- **Source:** js/mta_serviceflow.js:6-10, 29

<a id="ep-get-1-device-mta-statusinfo"></a>
#### `GET /1/Device/MTA/StatusInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [mta_linestatus](fizz-cusadmin-pages-and-help.md#page-mta_linestatus) (hidden (intended: MTA > Status))

- **Purpose** (mta_linestatus): eMTA provisioning and line/call status.
- **Request format** (mta_linestatus): GET (once on load, no polling)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `telDhcp` | string | Success \| Fail \| Process \| Error | MTA DHCP step | UI + live | "N/A" |
| `telSec` | string | BASIC \| HYBRID \| SECURE | PacketCable security flow | UI + live | "BASIC" |
| `telTftp` | string | Success \| Process | config file download step | UI + live | "Process" |
| `telReg` | string | Success \| Process \| other | provisioning complete | UI + live | "Fail" |
| `voiceProtocol` | string | 1 \| 2 | voice signalling protocol selector (exact meaning not in code) | UI + live | "1" |
| `Line1RegState/Line2RegState` | string | Success \| Registering \| Fail \| Not Registered | line registration | UI code |  |
| `line1CallState/line2CallState` | string | Not Initialized \| Off-Hook(Talking) \| Off-Hook(RingBack) \| Off-Hook(Dial) \| Off-Hook \| On-Hook(Ringing) \| On-Hook \| On-Hook(Voice mail) | hook/call state | UI code |  |
| `Line1RegState` | str |  | (not used by the web UI; observed in the live response) | live only | "Not configured" |
| `Line2RegState` | str |  | (not used by the web UI; observed in the live response) | live only | "Not configured" |
| `Line3RegState` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `Line4RegState` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `line1CallState` | str |  | (not used by the web UI; observed in the live response) | live only | "On-Hook" |
| `line2CallState` | str |  | (not used by the web UI; observed in the live response) | live only | "On-Hook" |
| `line3CallState` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `line4CallState` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `Line1IMPU` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `Line2IMPU` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `NumberOfSLIC` | null |  | (not used by the web UI; observed in the live response) | live only | null |

- **Notes** (mta_linestatus): Single object (collection without listName, rendered per model).
- **Source:** js/mta_linestatus.js:8-11, 31; mta_linestatus.html:18-222

### Menu
<a id="ep-get-1-device-menu-battery"></a>
#### `GET /1/Device/Menu/Battery`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Battery charge level
- **Request format** (session): $.get (cache-buster added by $.ajaxSetup({cache:false})); text parsed with $.parseJSON

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `BatteryMenuList` | string | 0-100, '101' = no battery | Battery percent | UI + live | "101" |

- **Notes** (session): Then calls Menu/BatteryCharging
- **Source:** js/mainApp.js:284-305

<a id="ep-get-1-device-menu-batterycharging"></a>
#### `GET /1/Device/Menu/BatteryCharging`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Battery charging state
- **Request format** (session): $.get; text parsed with $.parseJSON

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `BatteryChargingList` | string | 'Charge' \| 'Discharge' | Charging state | UI + live | "nobattery" |
- **Source:** js/mainApp.js:289-304

<a id="ep-get-1-device-menu-main"></a>
#### `GET /1/Device/Menu/Main`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Top-level menu list (including visibility and the selected item)
- **Request format** (session): GET with _=<timestamp> (Backbone)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `MenuList` | array |  | Wrapper key | UI code |  |
| `index` | string/int |  | Main menu index (hash /m/<index>) | UI + live | 1 |
| `tagName` | string |  | Internal name | UI + live | ‹redacted› |
| `langTagId` | string | Status, Basic, Wireless, Advanced, Security, Admin, MTA, Wizard | Dict suffix: Menu_<id>, Title_<id>, Subtitle_<id> | UI + live | "Status" |
| `hyperLink` | string |  | Template id of the default page | UI + live | "status_overview" |
| `visible` | bool |  | false = hidden | UI + live | true |
| `selected` | bool |  | Currently selected main menu | UI + live | false |
| `subIndex` | string/int |  | Default/selected submenu index | UI + live | 0 |
- **Source:** js/mainApp.js:44-58,257-260,326-337

<a id="ep-post-1-device-menu-main"></a>
#### `POST /1/Device/Menu/Main`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Tell the server which main menu (and submenu) is now selected; changes what /1/Device/Menu/Sub returns
- **Request format** (session): form: model=<JSON of the menu item>&csrf=<token> (adds _method=PUT and X-HTTP-Method-Override only if menu items carry an 'id')

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `index` | string |  | Main menu id from the hash (/m/<menuId>) |
| `subIndex` | string |  | Submenu id from the hash (/s/<subMenuId>) |
| `selected` | bool |  | true (set by menus.select()) |
| `tagName/langTagId/hyperLink/visible` | mixed |  | Echoed from GET |

- **Notes** (session): On success, GET /1/Device/Menu/Sub, then the page of the selected submenu is loaded. All <a> clicks are blocked while pending. Navigation-state write only.
- **Source:** js/mainApp.js:384-403

<a id="ep-get-1-device-menu-sub"></a>
#### `GET /1/Device/Menu/Sub`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Submenus of the currently selected main menu
- **Request format** (session): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `SubMenuList` | array |  | Wrapper key | UI code |  |
| `index` | string/int |  | Submenu index (/s/<index>) | UI + live | 0 |
| `mainIndex` | string/int |  | Parent main menu index | UI + live | 4 |
| `langTagId` | string |  | Dict key of the label (e.g. Menu_Status_Overview) | UI + live | "Menu_Admin_Management" |
| `hyperLink` | string |  | Template id, e.g. status_overview -> loads status_overview.html | UI + live | "admin_management" |
| `visible` | bool |  | false = hidden (how Fizz hides pages) | UI + live | true |
| `selected` | bool |  | Page to load | UI + live | false |
| `SubMenuList[].tagName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

- **Notes** (session): Depends on the server-side selection made via POST Menu/Main
- **Source:** js/mainApp.js:61-65,133-135,145-168,392

<a id="ep-post-1-device-menu-sub"></a>
#### `POST /1/Device/Menu/Sub`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Tell the server which submenu/page is now selected
- **Request format** (session): form: model=<JSON of the submenu item>&csrf=<token> (adds _method=PUT if items carry an 'id')

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `index` | string |  | Submenu id (/s/<subMenuId>) |
| `mainIndex` | string |  | Main menu id (/m/<menuId>) |
| `loadurl` | string |  | Template id from the hash (e.g. 'status_system') |
| `selected` | bool |  | true |
| `langTagId/hyperLink/visible` | mixed |  | Echoed |

- **Notes** (session): On success, $('#maincontent').load(loadUrl + '.html'). Clears the isEdit cookies. Leaving with unsaved edits asks 'You have unsaved changes, are you sure to leave page?'.
- **Source:** js/mainApp.js:404-433

### MoCA
<a id="ep-get-1-device-moca"></a>
#### `GET /1/Device/MoCA`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_moca](fizz-cusadmin-pages-and-help.md#page-status_moca) (Status > MoCA (hidden on Fizz)), [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) (hidden (Basic > MoCA))

- **Purpose** (status_moca): MoCA interface status (same URL as the Basic > MoCA settings model)
- **Purpose** (basic_moca): Read the MoCA configuration.
- **Request format** (status_moca): GET with _=<timestamp>
- **Request format** (basic_moca): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `fwVersion` | string |  | MoCA firmware | UI + live | "" |
| `mocaMac` | string |  | MoCA MAC | UI + live | "" |
| `coaxTx` | string |  | Bytes sent | UI + live | "" |
| `coaxRx` | string |  | Bytes received | UI + live | "" |
| `fs_mode` | string | 0,1,2,5 | Channel plan | UI + live | "0" |
| `mocaLink` | string |  | Link status | UI + live | "" |
| `mocaNTSecurity` | string |  | Network security | UI + live | "OFF" |
| `mocaLinkuptime` | string |  | Seconds | UI + live | "" |
| `mocaCurrentVersion` | string |  | Running MoCA version | UI + live | "" |
| `moca_status` | string | ON \| OFF | MoCA enabled | UI + live | "OFF" |
| `fs_channel,fs_scan_start,fs_scan_end` | string |  | Channel and scan range in MHz (not shown) | UI code |  |
| `txpower` | string\|number | 0-12 | TX power level | UI + live | "" |
| `beaconpwr` | string\|number | 0-15 | Beacon power level | UI + live | "" |
| `password` | string | 12-17 digits | MoCA privacy password | UI + live | ‹redacted› |
| `nctype` | string | Auto Negotiated \| Preferred | Network-coordinator preference | UI + live | "Auto Negotiated" |
| `fs_channel` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `fs_scan_start` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `fs_scan_end` | null |  | (not used by the web UI; observed in the live response) | live only | null |

- **Notes** (basic_moca): Single object. The client adds UserType to the model after the fetch.
- **Source:** js/status_moca.js:8-11,38,43-56; js/basic_moca.js:4-8, 161-173

<a id="ep-post-1-device-moca"></a>
#### `POST (_method=PUT) /1/Device/MoCA`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) (hidden (Basic > MoCA))

- **Purpose** (basic_moca): Save the MoCA configuration.
- **Request format** (basic_moca): model=<JSON MoCA object>&csrf=<token>&_method=PUT. Sent with save('id', 1); id is numeric 1.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `moca_status` | string | ON \| OFF | Enable |
| `fs_mode` | string | 0 \| 1 \| 2 | Channel plan |
| `txpower` | string | '0'..'12' | TX power |
| `beaconpwr` | string | '0'..'15' | Beacon power |
| `mocaNTSecurity` | string | ON \| OFF | Security |
| `password` | string | ^[0-9]{12,17}$ | Password |
| `nctype` | string | Auto Negotiated \| Preferred | NC type |
| `fs_channel,fs_scan_start,fs_scan_end` | string |  | Echoed back |
| `UserType` | string |  | Client-added value that is also sent |
| `id` | number |  | 1 |

- **Notes** (basic_moca): Any inline error text present gives 'There are some unexcepted settings in webpage !'. 'Nothing changed.' if equal to the loaded data.
- **Source:** js/basic_moca.js:122-160

<a id="ep-get-1-device-moca-mocanode"></a>
#### `GET /1/Device/MoCA/MocaNode`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_moca](fizz-cusadmin-pages-and-help.md#page-status_moca) (Status > MoCA (hidden on Fizz))

- **Purpose** (status_moca): MoCA node table
- **Request format** (status_moca): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Moca_List` | array |  | Wrapper key | UI code |  |
| `nodeID` | string |  | Node ID | UI + live | ‹redacted› |
| `moca_mac` | string |  | Node MAC | UI + live | "" |
| `moca_version` | string |  | Node MoCA version | UI + live | "" |
| `rxPower` | string |  | Rx power | UI + live | "" |
| `txRate` | string |  | Tx PHY rate | UI + live | "" |
| `rxRate` | string |  | Rx PHY rate | UI + live | "" |
| `txPackets` | string |  | Tx packets | UI + live | "" |
| `rxPackets` | string |  | Rx packets | UI + live | "" |
| `rxpacketErrors` | string |  | Rx packet errors | UI + live | "" |
- **Source:** js/status_moca.js:12-16,39,58-63

### Router
<a id="ep-get-1-device-router-backup"></a>
#### `GET /1/Device/Router/Backup`
**Kind:** download · **Read-safe:** no — side effects / secrets · **Live:** — · **Pages:** [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) (Admin > Backup)

- **Purpose** (admin_backup): Download the encrypted configuration backup file (.cfg)
- **Request format** (admin_backup): Plain GET by browser navigation (session cookie). No params and no csrf.

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(binarybody)` | file |  | Encrypted config (CRC-checked on restore) |  |  |

- **Notes** (admin_backup): Marked readSafe=false because the download contains the full device configuration, including secrets.
- **Source:** admin_backup.html:17

<a id="ep-post-1-device-router-backup-restore"></a>
#### `POST /1/Device/Router/Backup/Restore`
**Kind:** action, upload · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) (Admin > Backup)

> ⚠️ Overwrites the whole configuration (then reboot)

- **Purpose** (admin_backup): Apply the uploaded config file (step 2)
- **Purpose** (admin_backup): Chita-only alternative: upload and restore in one multipart request
- **Request format** (admin_backup): POST form-urlencoded: model={"filename":"<name from Upload>"}&csrf=<token>. This is a Backbone 'create' with no id and no _method; the URL comes from urlRoot.
- **Request format** (admin_backup): multipart/form-data, same parts as Upload. The response is read as XML.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `filename` | string |  | result.name returned by the Upload step |
| `file` | binary |  | The .cfg file |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `<result>` | xml text |  | 1 = success (redirects to '/' after 2 s); otherwise a dict tag shown as the error |  |  |

- **Notes** (admin_backup): On success the page shows 'Restoring Successfuly, Reboot CM.' and immediately triggers the reboot step. On error it shows 'Saving failed.'
- **Notes** (admin_backup): Not used on Fizz (isChita() is false for CODA-4680-FIZ)
- **Source:** js/admin_backup.js:52, :63-77; js/admin_backup.js:87-108

<a id="ep-post-1-device-router-backup-upload"></a>
#### `POST /1/Device/Router/Backup/Upload`
**Kind:** upload · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_backup](fizz-cusadmin-pages-and-help.md#page-admin_backup) (Admin > Backup)

> ⚠️ Uploads a configuration file (step 1 of restore)

- **Purpose** (admin_backup): Upload a .cfg backup to the gateway (step 1 of restore)
- **Request format** (admin_backup): multipart/form-data form POST, submitted into a hidden iframe. Parts in order: (1) hidden text field 'file' whose value is String(window.file); since the page has <input id=file>, this is probably the literal '[object HTMLInputElement]'; (2) the file input itself, name='file', carrying the chosen .cfg. No csrf field and no _method.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `file(textpart)` | string |  | Artifact of data:{file:file}. Likely '[object HTMLInputElement]'. |
| `file(filepart)` | binary |  | The backup .cfg file |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `error` | number | 0 \| non-zero | 0 = upload OK; anything else shows the tag 'Info_File_Upload_Fail' (missing from the dict, so it displays 'Undefined') |  |  |
| `name` | string |  | Server-side stored file name, passed to the Restore step |  |  |

- **Notes** (admin_backup): With dataType 'form' the response is the iframe body.innerHTML, which is then JSON.parse()d. The server must therefore return bare JSON text, e.g. {"error":0,"name":"xxx.cfg"}.
- **Source:** js/admin_backup.js:51-86; lib/ajaxfileupload.js:24-48, :141-159, :164-177

<a id="ep-get-1-device-router-capability"></a>
#### `GET /1/Device/Router/Capability`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability) (Basic > Gateway Function), [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (basic_capability): Load the gateway capability settings.
- **Purpose** (admin_diag): Get the router mode to choose the destination label and Help body
- **Request format** (basic_capability): GET, no body (cache-buster _=).
- **Request format** (admin_diag): jQuery $.get with no cache-buster. The response is parsed with $.parseJSON.

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `gatewayOnOff` | string | ON \| OFF | Router function | UI + live | ‹redacted› |
| `mode` | string | docsis \| lanaswan \| auto \| disable | WAN mode | UI + live | "docsis" |
| `routerMode` | string | Ipv4 \| Ipv6 \| Dualstack | DOCSIS router IP mode | UI + live | "Dualstack" |
| `uPnpOnOff` | string | ON \| OFF | UPnP | UI + live | "ON" |
| `sipAlgOnOff` | string | ON \| OFF | SIP ALG | UI + live | ‹redacted› |
| `EasyConnectOnOff` | string | 'true' \| 'false' | EasyConnect | UI + live | "false" |
| `HnapOnOff,UsbOnOff` | string | ON \| OFF | HNAP and USB (not shown) | UI code |  |
| `RgBridgeHidden` | string | 'true' \| 'false' | Chita-only visibility flag | UI + live | "true" |
| `modelName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `HnapOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `UsbOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |

- **Notes** (basic_capability): Single JSON object (models[0]). After the fetch the page adds showMSO on the client.
- **Notes** (admin_diag): Shared endpoint, also used by other pages
- **Source:** js/basic_capability.js:4-8, 120-134; js/admin_diag.js:140-151

<a id="ep-post-1-device-router-capability"></a>
#### `POST (_method=PUT) /1/Device/Router/Capability`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability) (Basic > Gateway Function)

> ⚠️ Can switch the gateway to bridge mode (gatewayOnOff) — Wi-Fi off; Fizz says only a factory reset brings it back

- **Purpose** (basic_capability): Save the capability settings. Can reboot the modem.
- **Request format** (basic_capability): application/x-www-form-urlencoded: model=<JSON of the whole capability object>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with model.save('id','1').

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `gatewayOnOff` | string | ON \| OFF | Router function |
| `mode` | string | docsis \| lanaswan \| auto | WAN mode |
| `routerMode` | string | Ipv4 \| Ipv6 \| Dualstack | Router mode |
| `uPnpOnOff` | string | ON \| OFF | UPnP |
| `sipAlgOnOff` | string | ON \| OFF | SIP ALG |
| `EasyConnectOnOff` | string | 'true' \| 'false' | EasyConnect |
| `HnapOnOff,model.UsbOnOff,model.RgBridgeHidden` | string |  | Echoed back from the GET |
| `showMSO` | string | 'true' \| 'false' | Client-only flag that is also sent |
| `id` | string |  | Always '1' |

- **Notes** (basic_capability): If gatewayOnOff, mode or routerMode changed, success shows 'Your changes have been saved. modem will reboot, please wait...'; otherwise 'Your changes have been saved.'. If nothing changed: 'Nothing changed.'. Bug: the error callback re-enables #btnSaveAll instead of #btnApply, so Save stays disabled after a failure.
- **Source:** js/basic_capability.js:87-116

<a id="ep-get-1-device-router-dmz"></a>
#### `GET /1/Device/Router/DMZ`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz) (Basic > DMZ)

- **Purpose** (basic_dmz): Read the DMZ settings.
- **Request format** (basic_dmz): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `enable` | string | ON \| OFF | DMZ on/off | UI + live | "OFF" |
| `host` | string |  | DMZ host IPv4 | UI + live | ‹redacted› |
| `privateLan` | string |  | Gateway LAN IP (for validation) | UI + live | ‹redacted› |
| `subMask` | string |  | LAN mask (for validation) | UI + live | ‹redacted› |

- **Notes** (basic_dmz): Single object.
- **Source:** js/basic_dmz.js:6-10, 95-103

<a id="ep-post-1-device-router-dmz"></a>
#### `POST (_method=PUT) /1/Device/Router/DMZ`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_dmz](fizz-cusadmin-pages-and-help.md#page-basic_dmz) (Basic > DMZ)

- **Purpose** (basic_dmz): Save the DMZ settings.
- **Request format** (basic_dmz): application/x-www-form-urlencoded: model=<JSON of the DMZ object>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with save('id','1').

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `enable` | string | ON \| OFF | DMZ on/off |
| `host` | string | LAN-subnet IPv4 (see UI checks); left unchanged when disabling | DMZ host IP |
| `privateLan,model.subMask` | string |  | Echoed back |
| `id` | string |  | '1' |

- **Notes** (basic_dmz): 'Nothing changed.' if equal to the loaded data. Success: 'Your changes have been saved.'.
- **Source:** js/basic_dmz.js:164-215

<a id="ep-get-1-device-router-location"></a>
#### `GET /1/Device/Router/Location`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [advanced_location](fizz-cusadmin-pages-and-help.md#page-advanced_location) (Advanced > Device Location)

- **Purpose** (advanced_location): Read the stored device location.
- **Request format** (advanced_location): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `locationText` | string |  | Location text, JS escape()-encoded (e.g. 'Living%20Room') | UI + live | ‹redacted› |

- **Notes** (advanced_location): Single object. Cancel re-fetches.
- **Source:** js/advanced_location.js:4-8, 71-78, 119-127

<a id="ep-post-1-device-router-location"></a>
#### `POST (_method=PUT) /1/Device/Router/Location`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_location](fizz-cusadmin-pages-and-help.md#page-advanced_location) (Advanced > Device Location)

- **Purpose** (advanced_location): Save the device location text.
- **Request format** (advanced_location): model=<JSON location object>&csrf=<token>&_method=PUT (save('id','1') on each model in the collection, normally one).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `locationText` | string | <=255 chars raw | escape()-encoded location |
| `id` | string |  | '1' |

- **Notes** (advanced_location): 'Nothing changed.' if unchanged.
- **Source:** js/advanced_location.js:91-118

<a id="ep-get-1-device-router-portforward"></a>
#### `GET /1/Device/Router/PortForward`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) (Basic > Port Forwarding)

- **Purpose** (basic_pf): Load page n of the PF rules (20 per page).
- **Query:** `?page={n}`
- **Request format** (basic_pf): GET with query page=<1-based page number>; jQuery appends &_=<timestamp>.

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | Up to 20 rules (same fields as /all) | UI + live | "(empty list)" |
| `total` | number |  | Total rule count | UI + live | "0" |
| `enable` | str |  | (not used by the web UI; observed in the live response) | live only | "ON" |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `page` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |

- **Notes** (basic_pf): Called on page click and after every add, edit or delete to refresh the current page. An add jumps to the last page.
- **Source:** js/basic_pf.js:937-958

<a id="ep-post-1-device-router-portforward"></a>
#### `POST (_method=DELETE / _method=PUT or plain) /1/Device/Router/PortForward`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) (Basic > Port Forwarding)

- **Purpose** (basic_pf): Turn all port forwarding rules on or off.
- **Purpose** (basic_pf): Add one port forwarding rule.
- **Purpose** (basic_pf): Edit an existing port forwarding rule.
- **Purpose** (basic_pf): Delete one port forwarding rule.
- **Purpose** (basic_pf): UNREACHABLE legacy bulk save (saveAll). Its click binding is commented out. It documents an alternate batch format.
- **Request format** (basic_pf): application/x-www-form-urlencoded: model=<JSON of the Status object with the new allRulesOnOff and an added key "_method":"PUT">&csrf=<token>. Sent with model.save({'_method':'PUT'}).
- **Request format** (basic_pf): application/x-www-form-urlencoded: model=<JSON rule with "_method":"POST">&csrf=<token>. No form _method field, because RulesInfo.isNew() always returns true, so Backbone uses 'create'.
- **Request format** (basic_pf): application/x-www-form-urlencoded: model=<JSON of the full edited rule including id and "_method":"PUT">&csrf=<token>. No form _method field.
- **Request format** (basic_pf): application/x-www-form-urlencoded: model=<JSON of the rule as listed, including id, plus "_method":"DELETE">&csrf=<token>. No form _method field.
- **Request format** (basic_pf): model={"enable":"ON|OFF","Rules_List":[<rule objects>],"id":1}&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `allRulesOnOff` | string | ON \| OFF | New master state |
| `privateLan,model.subMask` | string |  | Echoed back from Status |
| `appName` | string | <=15 chars (maxlength), checkPFruleName charset, unique | Rule name |
| `protocol` | string | UDP \| TCP \| BOTH \| GRE \| ESP | Protocol |
| `pubStart,model.pubEnd` | string | 1-65535, start<=end, no overlap | Public ports |
| `priStart,model.priEnd` | string | 1-65535, start<=end | Private ports |
| `localIpAddr` | string | in the LAN subnet, != LAN IP | LAN host |
| `remoteOnOff` | string | Any \| Specific | UI flag that is also sent |
| `remoteIpStar,model.remoteIpEnd` | string | default 0.0.0.0 / 255.255.255.255 | Remote range |
| `ruleOnOff` | string | ON \| OFF (default ON) | Rule enabled |
| `origin` | string | '1' | Origin |
| `id` | string\|number |  | Rule id from GET |
| `(allrulefields)` | string |  | Same keys and rules as Add |
| `(otherrulefields)` | string |  | Echoed back |
| `enable` | string | ON \| OFF | Master switch |
| `Rules_List` | array |  | Full rule list |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `ids` | object | e.g. {"TCP":"7"}. Chita builds split BOTH into ids.TCP and ids.UDP. | New rule id(s) keyed by protocol string |  |  |

- **Notes** (basic_pf): Fires immediately when the non-selected button is clicked. Success has no message; failure shows 'Saving failed.'.
- **Notes** (basic_pf): Blocked on the client when total>=256 ('The rule list has reached the max number.'). Also blocked when nothing differs from the default rule ('Nothing changed.'). On success the page waits 2 s, then closes the modal and shows 'Your changes have been saved.'.
- **Notes** (basic_pf): Quirk: before editing, the page replaces double quotes in appName with '&quot;'. If the user does not retype the name, the literal '&quot;' is sent.
- **Notes** (basic_pf): Sent after the confirm modal. On success the page re-fetches the current page (or the previous one if this page is now empty) and closes the modal after 2 s. Client bug: the local cache drops the deleted rule only when its index is >0.
- **Notes** (basic_pf): Nothing in the UI triggers this ('click #btnSaveAll' is commented out). Do not rely on the firmware accepting it.
- **Source:** js/basic_pf.js:79-104; js/basic_pf.js:649-752 (save at 685), 841-855; js/basic_pf.js:786-794, 649-752; js/basic_pf.js:107-166 (save at 131); js/basic_pf.js:864-907

<a id="ep-get-1-device-router-portforward-status"></a>
#### `GET /1/Device/Router/PortForward/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) (Basic > Port Forwarding)

- **Purpose** (basic_pf): Read the master switch and the LAN IP and mask used to validate the local IP.
- **Request format** (basic_pf): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `allRulesOnOff` | string | ON \| OFF | Master switch for all PF rules | UI + live | "ON" |
| `privateLan` | string |  | Gateway LAN IP | UI + live | ‹redacted› |
| `subMask` | string |  | LAN mask | UI + live | ‹redacted› |

- **Notes** (basic_pf): Single JSON object.
- **Source:** js/basic_pf.js:33-36, 911-917

<a id="ep-get-1-device-router-portforward-all"></a>
#### `GET /1/Device/Router/PortForward/all`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pf](fizz-cusadmin-pages-and-help.md#page-basic_pf) (Basic > Port Forwarding)

- **Purpose** (basic_pf): Load every PF rule (for duplicate and overlap checks) and the total. Page 1 is taken from it on the client.
- **Request format** (basic_pf): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | All rules | UI + live | "(empty list)" |
| `Rules_List[].id` | string\|number |  | Rule id used for edit and delete | UI code |  |
| `Rules_List[].appName` | string |  | Application name | UI code |  |
| `Rules_List[].pubStart,pubEnd` | string |  | Public port range | UI code |  |
| `Rules_List[].priStart,priEnd` | string |  | Private port range | UI code |  |
| `Rules_List[].protocol` | string | UDP \| TCP \| BOTH \| GRE \| ESP | Protocol | UI code |  |
| `Rules_List[].localIpAddr` | string |  | LAN target | UI code |  |
| `Rules_List[].remoteIpStar,remoteIpEnd` | string | 0.0.0.0-255.255.255.255 = Any | Allowed remote source range | UI code |  |
| `Rules_List[].ruleOnOff` | string | ON \| OFF | Rule enabled | UI code |  |
| `Rules_List[].origin` | string | '1' user-created; '2' system-created and read-only in the UI (probably UPnP or ACS; not confirmed) | Origin of the rule | UI code |  |
| `total` | number |  | Total rule count | UI + live | 0 |

- **Notes** (basic_pf): The response is one object (no listName). The page reads models[0].get('Rules_List') and .get('total').
- **Source:** js/basic_pf.js:918-935

<a id="ep-get-1-device-router-porttrigger"></a>
#### `GET /1/Device/Router/PortTrigger`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) (Basic > Port Triggering)

- **Purpose** (basic_pt): Page n of the PT rules (20 per page).
- **Query:** `?page={n}`
- **Request format** (basic_pt): GET ?page=<1-based>&_=<ts>.

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | Up to 20 rules | UI + live | "(empty list)" |
| `total` | number |  | Rule count | UI + live | "0" |
| `enable` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `page` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |

- **Notes** (basic_pt): Called after each add, edit or delete and on page click.
- **Source:** js/basic_pt.js:620-635

<a id="ep-post-1-device-router-porttrigger"></a>
#### `POST (_method=DELETE / _method=PUT or plain) /1/Device/Router/PortTrigger`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) (Basic > Port Triggering)

- **Purpose** (basic_pt): Turn all port triggering rules on or off.
- **Purpose** (basic_pt): Add a PT rule.
- **Purpose** (basic_pt): Edit a PT rule.
- **Purpose** (basic_pt): Delete a PT rule.
- **Purpose** (basic_pt): UNREACHABLE legacy bulk save (saveAll): model={"enable":...,"Rules_List":[...],"id":1}.
- **Request format** (basic_pt): application/x-www-form-urlencoded: model=<Status JSON with the new allRulesOnOff and "_method":"PUT">&csrf=<token>.
- **Request format** (basic_pt): application/x-www-form-urlencoded: model=<JSON rule with "_method":"POST">&csrf=<token>. No form _method field (isNew() is always true).
- **Request format** (basic_pt): model=<full rule JSON including id and "_method":"PUT">&csrf=<token>.
- **Request format** (basic_pt): model=<rule JSON including id and "_method":"DELETE">&csrf=<token>.
- **Request format** (basic_pt): model=<JSON>&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `allRulesOnOff` | string | ON \| OFF | New state |
| `appName` | string | <=15 chars, unique | Name |
| `pubStart,model.pubEnd` | string | 1-65535 | Trigger ports |
| `priStart,model.priEnd` | string | 1-65535 | Target ports |
| `protocol` | string | BOTH \| TCP \| UDP (or 'Both' if left at the default) | Protocol |
| `timeout` | string | 50-30000 | ms |
| `twowayOnOff` | string | ON \| OFF | Two-way |
| `ruleOnOff` | string | ON \| OFF | Enabled |
| `id` | string\|number |  | Rule id |
| `(rulefields)` | string |  | Same keys as Add |

- **Notes** (basic_pt): Immediate on click. Failure shows 'Saving failed.'.
- **Notes** (basic_pt): Blocked when total==256. The success callback does not check errCode; any 2xx JSON counts as success. The page then re-fetches the last page.
- **Notes** (basic_pt): Same '&quot;' appName quirk as PF.
- **Notes** (basic_pt): Sent after the confirm modal. The page then re-fetches the current page.
- **Notes** (basic_pt): The click binding is commented out. Nothing in the UI triggers it.
- **Source:** js/basic_pt.js:76-101; js/basic_pt.js:399-462 (save at 428), 529-543; js/basic_pt.js:489-497, 399-462; js/basic_pt.js:104-163 (save at 128); js/basic_pt.js:552-595

<a id="ep-get-1-device-router-porttrigger-status"></a>
#### `GET /1/Device/Router/PortTrigger/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) (Basic > Port Triggering)

- **Purpose** (basic_pt): Read the master switch for port triggering.
- **Request format** (basic_pt): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `allRulesOnOff` | string | ON \| OFF | Master switch | UI + live | "OFF" |

- **Notes** (basic_pt): Single object.
- **Source:** js/basic_pt.js:30-33, 599-605

<a id="ep-get-1-device-router-porttrigger-all"></a>
#### `GET /1/Device/Router/PortTrigger/all`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_pt](fizz-cusadmin-pages-and-help.md#page-basic_pt) (Basic > Port Triggering)

- **Purpose** (basic_pt): All PT rules plus the total.
- **Request format** (basic_pt): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | All rules | UI + live | "(empty list)" |
| `Rules_List[].id` | string\|number |  | Rule id | UI code |  |
| `Rules_List[].appName` | string |  | Name | UI code |  |
| `Rules_List[].pubStart,pubEnd` | string |  | Trigger port range | UI code |  |
| `Rules_List[].priStart,priEnd` | string |  | Target port range | UI code |  |
| `Rules_List[].protocol` | string | BOTH \| TCP \| UDP | Protocol | UI code |  |
| `Rules_List[].timeout` | string | 50-30000 | Timeout (ms) | UI code |  |
| `Rules_List[].twowayOnOff` | string | ON \| OFF | Two-way | UI code |  |
| `Rules_List[].ruleOnOff` | string | ON \| OFF | Enabled | UI code |  |
| `total` | number |  | Rule count | UI + live | 0 |

- **Notes** (basic_pt): One object (no listName). Page 1 is sliced on the client.
- **Source:** js/basic_pt.js:606-618

<a id="ep-get-1-device-router-sysinfo"></a>
#### `GET /1/Device/Router/SysInfo`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [status_system](fizz-cusadmin-pages-and-help.md#page-status_system) (Status > System Information)

- **Purpose** (status_overview): System overview (shared with Status > System Information)
- **Purpose** (status_system): System information
- **Request format** (status_overview): GET with query _=<timestamp> only
- **Request format** (status_system): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Model` | string | e.g. 'CODA-4680-FIZ (2A)' | Model plus HW version | UI + live | "CODA-4680-FIZ (2A)" |
| `ModelReport` | string | e.g. 'CODA-4680-FIZ' | Model name | UI + live | "CODA-4680-FIZ" |
| `SoftwareVersion` | string |  | Firmware version | UI + live | "7.3.5.1.2b21" |
| `SerialNum` | string |  | Gateway serial number | UI + live | ‹redacted› |
| `sysTime` | string |  | Current system time | UI + live | ‹redacted› |
| `systemLanUptime` | int/string |  | LAN uptime in seconds | UI + live | "10636" |
| `systemWanUptime` | int/string |  | WAN uptime in seconds | UI + live | "10534" |
| `wanIP` | array or JS-array-literal string | '' / '0.0.0.0' / ' ' mean absent | [IPv4, IPv6]. The client eval()s it. | UI + live | ‹redacted› |
| `dns` | string |  | WAN DNS servers (comma list) | UI + live | ‹redacted› |
| `secDNS` | string | 'none' = not shown | Secondary DNS | UI + live | ‹redacted› |
| `lanAsWanMode` | int |  | 1 = Ethernet WAN mode | UI + live | "0" |
| `SecondaryRgStatus` | string | '0' In Progress, '1' Completed, '2' Disabled | Additional provisioning state | UI + live | "3" |
| `routerMode` | string | 'Bridge' or other | Router or bridge mode | UI + live | "Dualstack" |
| `rfMac` | string | e.g. xx:xx:xx:xx:xx:xx | HFC (cable RF) MAC | UI + live | ‹redacted› |
| `tz` | string | see uiFields; '--' = none | Time zone code | UI + live | "7_2_1" |
| `wanRx` | string |  | WAN bytes received since boot (formatted) | UI + live | "2.65G Bytes" |
| `wanTx` | string |  | WAN bytes sent (formatted) | UI + live | "275.51M Bytes" |
| `privLanIP` | string |  | LAN IP/prefix | UI + live | ‹redacted› |
| `lanRx` | string |  | LAN bytes received | UI + live | "176.95M Bytes" |
| `lanTx` | string |  | LAN bytes sent | UI + live | "1.4G Bytes" |
| `deviceId` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `modelName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `vendorName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `HwVersion` | str |  | (not used by the web UI; observed in the live response) | live only | "2A" |
| `ApiVersion` | str |  | (not used by the web UI; observed in the live response) | live only | "1.12.1" |
| `GuiStyle` | str |  | (not used by the web UI; observed in the live response) | live only | "other" |
| `webType` | str |  | (not used by the web UI; observed in the live response) | live only | "CODA-4582-RES" |
| `ssidRepeat` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `wifiChip` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `DeploymentName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `QRCodeURLIOS` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `QRCodeURLAndroid` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `HitronCloudStatus` | bool |  | (not used by the web UI; observed in the live response) | live only | true |
| `MeshEnable` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `lanName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `wanName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `wanRxPkts` | str |  | (not used by the web UI; observed in the live response) | live only | "2737377" |
| `wanTxPkts` | str |  | (not used by the web UI; observed in the live response) | live only | "859955" |
| `onDST` | str |  | (not used by the web UI; observed in the live response) | live only | "false" |

- **Notes** (status_overview): Collection without listName; models[0] is used. The client rewrites systemLanUptime, systemWanUptime and wanIP in the local model for display only.
- **Notes** (status_system): Same endpoint as Status > Overview. Fetched once per page load.
- **Source:** js/status_overview.js:3-5,21,27-64; status_overview.html:106-122; js/status_system.js:2-4,12,16-41; status_system.html:11-125

<a id="ep-get-1-device-router-tr069"></a>
#### `GET /1/Device/Router/TR069`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [advanced_tr069](fizz-cusadmin-pages-and-help.md#page-advanced_tr069) (Advanced > TR-069 (hidden on Fizz))

- **Purpose** (advanced_tr069): Read TR-069 settings
- **Request format** (advanced_tr069): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `tr069Url` | string |  | ACS URL | UI + live | ‹redacted› |
| `<other>` | mixed |  | Any other attributes are kept in the model and echoed back on save (not shown in the UI) | UI code |  |
- **Source:** js/advanced_tr069.js:5-9,75-79,121-126

<a id="ep-post-1-device-router-tr069"></a>
#### `POST (_method=PUT) /1/Device/Router/TR069`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_tr069](fizz-cusadmin-pages-and-help.md#page-advanced_tr069) (Advanced > TR-069 (hidden on Fizz))

- **Purpose** (advanced_tr069): Save the TR-069 ACS URL
- **Request format** (advanced_tr069): form: model=<JSON of the model with tr069Url and "id":"1">&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. save('id','1') sets id before sync, so Backbone treats it as an update.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `tr069Url` | string | must match the http(s) URL regex | ACS URL |
| `id` | string | '1' | Forced to '1' |

- **Notes** (advanced_tr069): One POST per model in the collection (normally 1). Not sent if unchanged. Success: 'Your changes have been saved.' Error: 'Saving failed.'
- **Source:** js/advanced_tr069.js:93-120

### Routing
<a id="ep-get-1-device-routing"></a>
#### `GET /1/Device/Routing`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [advanced_rip](fizz-cusadmin-pages-and-help.md#page-advanced_rip) (hidden (Advanced > RIP Control))

- **Purpose** (advanced_rip): Read the RIP configuration per interface.
- **Request format** (advanced_rip): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `RIPs_List` | array |  | One entry per interface (listName, unwrapped); expected to hold 2 entries | UI code |  |
| `RIPs_List[].ripInterface` | string\|number | 1 = CPE \| 0 = Cable | Interface | UI + live | 0 |
| `RIPs_List[].enable` | string | 'true' \| 'false' | Whether this interface is the active RIP interface | UI + live | "true" |
| `RIPs_List[].enableAll` | string | 'true' \| 'false' | RIP global on/off | UI + live | "false" |
| `RIPs_List[].ripSendType,ripRecType` | string | 0-3 | Versions | UI code |  |
| `RIPs_List[].ripInterval` | string\|number | 5-65535 | Update interval (s) | UI + live | ‹redacted› |
| `RIPs_List[].ripMetric` | string | 1-15 | Default metric | UI + live | ‹redacted› |
| `RIPs_List[].ripAuthType` | string | 0 \| 1 \| 2 | Auth | UI + live | 0 |
| `RIPs_List[].ripKey` | string |  | Auth key (escape()-encoded) | UI + live | ‹redacted› |
| `RIPs_List[].ripKeyID` | string\|number |  | Key ID | UI + live | ‹redacted› |
| `RIPs_List[].ripNeighborD` | string |  | Neighbour IP (display) | UI + live | ‹redacted› |
| `RIPNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
| `RIPs_List[].ripSendType` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
| `RIPs_List[].ripRecType` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/advanced_rip.js:4-9, 163-181

<a id="ep-post-1-device-routing"></a>
#### `POST (_method=PUT) /1/Device/Routing`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_rip](fizz-cusadmin-pages-and-help.md#page-advanced_rip) (hidden (Advanced > RIP Control))

- **Purpose** (advanced_rip): Save the RIP configuration for both interfaces.
- **Request format** (advanced_rip): model=<JSON ARRAY of all RIP interface entries>&csrf=<token>&_method=PUT (collection.sync('update')).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[].ripInterface` | string\|number | 0 \| 1 | Interface id |
| `model[].enable` | string | 'true' \| 'false' | Selected interface |
| `model[].enableAll` | string | 'true' \| 'false' | Global enable |
| `model[].ripSendType,ripRecType` | string | 0-3 | Versions |
| `model[].ripInterval` | number | 5-65535 | Seconds |
| `model[].ripMetric` | string | 1-15 | Metric |
| `model[].ripAuthType` | string | 0 \| 1 \| 2 | Auth type |
| `model[].ripKey` | string |  | escape()-encoded key |
| `model[].ripKeyID` | number | 0-2147483647 | Key id |
| `model[].ripNeighborD` | string |  | Echoed back |

- **Notes** (advanced_rip): Any inline error text gives 'There are some unexcepted settings in webpage !'.
- **Source:** js/advanced_rip.js:139-162

<a id="ep-get-1-device-routing-staticrouter"></a>
#### `GET /1/Device/Routing/staticRouter`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [advanced_route](fizz-cusadmin-pages-and-help.md#page-advanced_route) (Advanced > Static Route)

- **Purpose** (advanced_route): List the static routes.
- **Request format** (advanced_route): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `StaticRouter_List` | array |  | Routes (listName, unwrapped) | UI + live | "(empty list)" |
| `StaticRouter_List[].Router_des` | string |  | Name | UI code |  |
| `StaticRouter_List[].Router_destIp` | string |  | Destination IP | UI code |  |
| `StaticRouter_List[].Router_mask` | string |  | Destination mask (not shown) | UI code |  |
| `StaticRouter_List[].Route_gateway` | string |  | Next-hop gateway | UI code |  |
| `StaticRouter_List[].RipOnOff` | string | ON \| OFF | Advertise via RIP | UI code |  |
| `StaticRouter_List[].RuleOnOff` | string | ON \| OFF | Route active | UI code |  |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |

- **Notes** (advanced_route): Fetched on page load only. There is no Cancel button.
- **Source:** js/advanced_route.js:13-18, 229-237

<a id="ep-post-1-device-routing-staticrouter"></a>
#### `POST (_method=DELETE / _method=PUT) /1/Device/Routing/staticRouter`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_route](fizz-cusadmin-pages-and-help.md#page-advanced_route) (Advanced > Static Route)

- **Purpose** (advanced_route): Replace the whole static route table.
- **Purpose** (advanced_route): Possible implicit per-route delete when Remove is clicked.
- **Request format** (advanced_route): application/x-www-form-urlencoded: model=<JSON ARRAY of all routes>&csrf=<token>&_method=PUT. Header X-HTTP-Method-Override: PUT. Sent with collection.sync('update').
- **Request format** (advanced_route): model=<JSON of the removed route>&csrf=<token>&_method=DELETE, header X-HTTP-Method-Override: DELETE (Backbone model.destroy()).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[].Router_des` | string | [A-Za-z0-9-_], <=20 chars (input maxlength), unique | Name |
| `model[].Router_destIp` | string | IPv4, last octet 0-254 | Destination |
| `model[].Router_mask` | string | '' for new routes | Mask |
| `model[].Route_gateway` | string | IPv4, last octet 1-254 | Gateway |
| `model[].RipOnOff` | string | ON \| OFF | RIP advertise |
| `model[].RuleOnOff` | string | ON \| OFF | Active |
| `*` | string |  | The removed route's fields including id |

- **Notes** (advanced_route): At most 16 entries. 'Nothing changed.' if equal to the loaded list.
- **Notes** (advanced_route): Remove calls this.model.destroy() without unsetting id first. If the GET items include 'id', Backbone sends this DELETE-override immediately, before Save. If they have no id, nothing is sent and the removal takes effect only through the Save list PUT.
- **Source:** js/advanced_route.js:208-228; js/advanced_route.js:163-170

### Time
<a id="ep-get-1-device-time"></a>
#### `GET /1/Device/Time`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_timesetting](fizz-cusadmin-pages-and-help.md#page-admin_timesetting) (Admin > Time Setting)

- **Purpose** (admin_timesetting): Read the SNTP/time-zone configuration
- **Request format** (admin_timesetting): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].sntpOnOff` | string | ON\|OFF | SNTP client enabled | UI + live | "ON" |
| `[].sntpTimeZone` | string | '<i>_<v>_<dst>', see the uiField options | Selected zone code | UI + live | "7_2_1" |
| `[].sntpSrvName` | string |  | NTP server host/IP | UI + live | ‹redacted› |
| `[].daylightOnOff` | string | ON\|OFF | Auto DST | UI + live | "ON" |
| `[].currentTimeZone` | string |  | Effective zone code | UI + live | "7_2_1" |
| `[].sntpPosixTimeZone` | string |  | POSIX TZ string, display-only | UI + live | ‹redacted› |
| `[].todOnOff/todTimeZone` | string |  | Legacy ToD settings (template disabled) | UI code |  |
| `daylightTime` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
- **Source:** js/admin_timesetting.js:4-8, :105-110, :128

<a id="ep-post-1-device-time"></a>
#### `POST (_method=PUT) /1/Device/Time`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_timesetting](fizz-cusadmin-pages-and-help.md#page-admin_timesetting) (Admin > Time Setting)

- **Purpose** (admin_timesetting): Save the SNTP settings
- **Request format** (admin_timesetting): POST form-urlencoded: model=<JSON of the whole model as fetched plus edits, plus "id":1>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `sntpOnOff` | string | ON\|OFF | SNTP enable |
| `sntpTimeZone` | string |  | Zone code |
| `sntpSrvName` | string |  | NTP server |
| `daylightOnOff` | string | ON\|OFF | Auto DST |
| `currentTimeZone,model.sntpPosixTimeZone,model.todOnOff,model.todTimeZone,...` | string |  | Echoed back unchanged from GET |
| `id` | number |  | Always 1 |

- **Notes** (admin_timesetting): The client blocks the save while any .error field is present ('There are some unexcepted settings in webpage !') or when nothing changed ('Nothing changed.'). After success it re-GETs /1/Device/Time and then shows 'Your changes have been saved.'
- **Source:** js/admin_timesetting.js:114-143 (sntpInfoList.at(0).save({id:1}))

### USB
<a id="ep-get-1-device-usb"></a>
#### `GET /1/Device/USB`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) (Admin > USB Storage)

- **Purpose** (admin_usb): Read the Samba share enable state
- **Request format** (admin_usb): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].btnSmbOnOff` | string | ON\|OFF | USB sharing enabled | UI + live | "OFF" |
| `lanip` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
- **Source:** js/admin_usb.js:4-8, :156-160

<a id="ep-post-1-device-usb"></a>
#### `POST (_method=PUT) /1/Device/USB`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) (Admin > USB Storage)

- **Purpose** (admin_usb): Enable or disable USB/Samba sharing
- **Request format** (admin_usb): model=<JSON of the fetched model with edits plus "id":"1">&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `btnSmbOnOff` | string | ON\|OFF | Sharing enable |
| `id` | string |  | Always "1" |

- **Notes** (admin_usb): Shows 'Nothing changed.' when nothing was modified
- **Source:** js/admin_usb.js:130-150

<a id="ep-post-1-device-usb-eject"></a>
#### `POST (_method=PUT) /1/Device/USB/Eject`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) (Admin > USB Storage)

> ⚠️ Unmounts the USB disk

- **Purpose** (admin_usb): Safely unmount/eject a USB share
- **Request format** (admin_usb): model={"removeDev":"<shareName>","id":"1"}&csrf=<token>&_method=PUT. The new RemoveUSB model has urlRoot /1/Device/USB/Eject; the id makes it an 'update'.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `removeDev` | string |  | shareName of the device row to eject |
| `id` | string |  | Always "1" |

- **Notes** (admin_usb): Success shows 'Now you can remove the USB device savely.' and re-fetches both lists. Failure shows 'Eject failed. Please refresh the list.' GroupView.removeDevice (js:39-53) would post the whole group model to the same URL, but no #removeDev element exists inside #sharedGroup, so that path is dead code.
- **Source:** js/admin_usb.js:80-99

<a id="ep-get-1-device-usb-list"></a>
#### `GET /1/Device/USB/List`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [admin_usb](fizz-cusadmin-pages-and-help.md#page-admin_usb) (Admin > USB Storage)

- **Purpose** (admin_usb): List the mounted USB partitions/shares
- **Request format** (admin_usb): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].id` | number\|string |  | Row number | UI code |  |
| `[].lanAddr` | string |  | Gateway LAN IP | UI code |  |
| `[].path` | string |  | Share path prefix | UI code |  |
| `[].shareName` | string |  | Share name. Used as the eject key. | UI code |  |
| `UsbList[]` | str |  | (not used by the web UI; observed in the live response) | live only | "(empty list)" |
- **Source:** js/admin_usb.js:12-17 (listName 'UsbList'), :161; admin_usb.html:82-86

### Users
<a id="ep-get-1-device-users-alive"></a>
#### `GET /1/Device/Users/Alive`
**Kind:** session · **Read-safe:** yes · **Live:** — · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Connectivity/keep-alive probe
- **Request format** (session): Synchronous $.ajax GET '/1/Device/Users/Alive?_=' + Math.random(), timeout 10000 ms

- **Notes** (session): Every 60 s. Body ignored. On failure: confirm('Connection failed, and page cannot be found.') then location='/'. Explicitly excluded from resetting the client idle countdown.
- **Source:** js/mainApp.js:494-515; lib/hitronSync.js:105

<a id="ep-get-1-device-users-csrf"></a>
#### `GET /1/Device/Users/CSRF`
**Kind:** session · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Get the CSRF token for Backbone writes
- **Request format** (session): $.getJSON('/1/Device/Users/CSRF?_=' + Math.random())

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `CSRF` | string |  | Token; if '' the hidden field is left unset (csrf= empty) | UI + live | ‹redacted› |

- **Notes** (session): Fetched once per index.html load. Unknown whether each call rotates the token.
- **Source:** js/mainApp.js:268-271

<a id="ep-post-1-device-users-login"></a>
#### `POST /1/Device/Users/Login`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Authenticate and create the session cookie
- **Request format** (session): form (application/x-www-form-urlencoded): model=<'{"username":"'+escape(u)+'", "password":"'+escape(p)+'"}'>; no csrf

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `result` | string |  | 'success' or a dict key naming the error (e.g. Error_Username_Wrong / Error_Password_Wrong; not enumerated in JS) |  |  |

- **Notes** (session): Response is parsed with $.parseJSON from text. On success: index.html#status_overview/m/1/s/0. Set-Cookie on this response is assumed (no token is handled in JS).
- **Source:** login.html:37-79

<a id="ep-post-1-device-users-logout"></a>
#### `POST /1/Device/Users/Logout`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

> ⚠️ Ends the session

- **Purpose** (session): End the session
- **Request format** (session): $.post with no data (empty body, no csrf)

- **Notes** (session): Goes to login.html on success or failure
- **Source:** js/mainApp.js:338-347

<a id="ep-get-1-device-users-manage"></a>
#### `GET /1/Device/Users/Manage`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js)), [admin_management](fizz-cusadmin-pages-and-help.md#page-admin_management) (Admin > Management)

- **Purpose** (session): Read the user list; the shell only uses idleTime for the client idle timer
- **Purpose** (admin_management): List the web-UI accounts and the current idle timeout
- **Request format** (session): $.get('/1/Device/Users/Manage?_=' + Math.random()); text parsed with $.parseJSON
- **Request format** (admin_management): GET with jQuery cache-buster ?_=<ts>, no other params

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Users_list` | array |  | Users | UI code |  |
| `Users_list[].idleTime` | int | 60,300,600,1200,1800,3600,7200 | Idle timeout in seconds | UI + live | "600" |
| `Users_list[].usertype` | int |  | 1 = MSO login (per admin_management.js) | UI + live | 2 |
| `[](collection;listNameUsers_list)` | array of objects |  | One entry per account. Element 0 is the logged-in account. | UI code |  |
| `adminUsername` | string |  | Account username, shown as the select option text | UI + live | ‹redacted› |
| `idleTime` | number\|string | 60\|300\|600\|1200\|1800\|3600\|7200 | Web session idle timeout in seconds | UI code |  |
| `usertype` | number | 1, 2, other | Account type of entry 0. 1 = MSO login (can change any account's username/password without the old password). 2 = rmadmin (only in commented-out code). | UI code |  |
| `UserNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |

- **Notes** (session): Write side (POST /1/Device/Users/Manage) belongs to Admin > Management
- **Notes** (admin_management): Whether this response also carries password data is not visible from the UI code. The template uses only adminUsername and idleTime.
- **Source:** js/mainApp.js:475-492; js/admin_management.js:14-19 (collection url, listName 'Users_list'), :116, :319 (fetch); renders at :131-150

<a id="ep-post-1-device-users-manage"></a>
#### `POST /1/Device/Users/Manage`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_management](fizz-cusadmin-pages-and-help.md#page-admin_management) (Admin > Management)

> ⚠️ Changes the admin password

- **Purpose** (admin_management): Change an account's password/username and/or the idle timeout
- **Request format** (admin_management): POST application/x-www-form-urlencoded: model=<JSON>&csrf=<#csrf_token>. This is a Backbone 'create' because the model has no id, so no _method or override header is sent. The URL comes from urlRoot. Example model: {"idleTime":"300","oldPassword":"OldPass1","newPassword":"NewPass%21","newPasswordConfirm":"NewPass%21","adminUsername":"admin"}

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `adminUsername` | string |  | The account being modified: the selected #adminUsername value. It is set last by save('adminUsername', ...) |
| `idleTime` | string (or number if unchanged from GET) | 60\|300\|600\|1200\|1800\|3600\|7200 | Idle timeout in seconds. Always present (copied from GET when untouched). |
| `NewUsername` | string, JS escape()-encoded | /^[\w-]+$/, maxlength 127. Optional. Required for MSO (usertype 1) on password/username saves. | New login name |
| `oldPassword` | string, JS escape()-encoded | 8-63 chars, no leading/trailing space. Omitted when MSO edits another account. | Current password of the account |
| `newPassword` | string, JS escape()-encoded | 8-63 chars, ASCII 0x20-0x7E, no leading/trailing space | New password |
| `newPasswordConfirm` | string, JS escape()-encoded |  | Must equal newPassword |

- **Notes** (admin_management): Idle-time-only save: if no text inputs are filled, the client deletes NewUsername, oldPassword, newPassword and newPasswordConfirm and sends {idleTime, adminUsername}. If idleTime is also unchanged, it shows 'Nothing changed.' and sends nothing. All string inputs are escape()d at input time (e.g. space becomes %20), and the server must unescape them. The client sets reload=1 when the selected account equals the logged-in one (element 0) or when idleTime changed. After errCode '000' with reload=1, the browser goes to login.html after 1000 ms, so expect the session to be invalidated. #btnApply is disabled while a field error is shown.
- **Source:** js/admin_management.js:2-4 (NewPasswordInfo urlRoot), :151-287 (saveChanges), :251 (save)

<a id="ep-get-1-device-users-name"></a>
#### `GET /1/Device/Users/Name`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js))

- **Purpose** (session): Logged-in user name for the nav bar
- **Request format** (session): $.get('/1/Device/Users/Name?_=' + Math.random()); response text parsed with $.parseJSON

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Name` | string |  | Login name (e.g. cusadmin) | UI + live | ‹redacted› |
- **Source:** js/mainApp.js:272-281

<a id="ep-get-1-device-users-type"></a>
#### `GET /1/Device/Users/Type`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [session](fizz-cusadmin-pages-and-help.md#page-session) (n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js)), [basic_capability](fizz-cusadmin-pages-and-help.md#page-basic_capability) (Basic > Gateway Function), [basic_moca](fizz-cusadmin-pages-and-help.md#page-basic_moca) (hidden (Basic > MoCA))

- **Purpose** (session): Is the current user the MSO (ISP) account?
- **Purpose** (basic_capability): Get the logged-in account type, used to decide whether to show the MSO-only EasyConnect row.
- **Purpose** (basic_moca): Account type, which decides which MoCA controls are shown.
- **Request format** (session): $.getJSON('/1/Device/Users/Type')
- **Request format** (basic_capability): $.getJSON, no body (the global ajaxSetup cache:false adds _=).
- **Request format** (basic_moca): $.getJSON (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Type` | string |  | '1' = MSO user (unlocks MSO-only controls), else normal user | UI + live | 2 |

- **Notes** (session): Not called by the shell itself; used by Basic > Capability and Basic > MoCA
- **Notes** (basic_capability): Shared endpoint. Called first; the Capability fetch runs in its callback.
- **Notes** (basic_moca): Called first. The MoCA fetch runs in its callback.
- **Source:** js/basic_capability.js:124-132; js/basic_moca.js:162-170; js/basic_capability.js:124-132; js/basic_moca.js:161-173

### WAN
<a id="ep-get-1-device-wan"></a>
#### `GET /1/Device/WAN`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan) (hidden (Basic > WAN Setup))

- **Purpose** (basic_wan): Read the WAN IPv4 and IPv6 configuration.
- **Request format** (basic_wan): GET (cache-buster _=).

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `WanDHCPOnOff` | string | ON \| OFF | WAN DHCP | UI + live | "ON" |
| `WanIp,WanSubmask,WanGw` | string |  | IPv4 WAN address, mask, gateway ('' = none) | UI code |  |
| `PriDNS,SecDNS` | string |  | IPv4 DNS | UI code |  |
| `Wan6Ip,Wan6Submask,Wan6Gw,Wan6DNS` | string |  | IPv6 WAN address, prefix length, gateway, DNS | UI code |  |
| `WanIp` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `WanSubmask` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `WanGw` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `PriDNS` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SecDNS` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Wan6Ip` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Wan6Submask` | int |  | (not used by the web UI; observed in the live response) | live only | 64 |
| `Wan6Gw` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `Wan6DNS` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `LanAsWan` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |

- **Notes** (basic_wan): Single object.
- **Source:** js/basic_wan.js:7-11, 181-188

<a id="ep-post-1-device-wan"></a>
#### `POST (_method=PUT) /1/Device/WAN`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [basic_wan](fizz-cusadmin-pages-and-help.md#page-basic_wan) (hidden (Basic > WAN Setup))

- **Purpose** (basic_wan): Save the WAN IPv4 configuration (static or DHCP). The CM reboots.
- **Request format** (basic_wan): model=<JSON WAN object>&csrf=<token>&_method=PUT (save('id','1')).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `WanDHCPOnOff` | string | ON \| OFF | DHCP |
| `WanIp,model.WanSubmask,model.WanGw` | string |  | Static IPv4 settings |
| `PriDNS,model.SecDNS` | string | IPv4 or '' | DNS |
| `Wan6Ip,Wan6Submask,Wan6Gw,Wan6DNS` | string |  | Echoed back |
| `id` | string |  | '1' |

- **Notes** (basic_wan): SIDE EFFECT: the CM reboots (pending message and help text). The validation chain is listed under uiFields.
- **Source:** js/basic_wan.js:125-180

### WiFi
<a id="ep-get-1-device-wifi-accesscontrol"></a>
#### `GET /1/Device/WiFi/AccessControl`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) (Wireless > Access Control)

- **Purpose** (wireless_access): Managed wireless client list.
- **Request format** (wireless_access): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Rules_List` | array |  | managed entries | UI + live | "(empty list)" |
| `hostName` | string |  | escape()-encoded host name | UI code |  |
| `macAddr` | string |  | MAC (client upper-cases) | UI code |  |
| `id` | string/int |  | row id (client unsets it) | UI code |  |
| `managed/allowChange` | string / bool |  | client defaults YES / true if absent | UI code |  |
| `MeshEnable` | string |  | '1' = read-only | UI + live | "0" |
| `blockType` | str |  | (not used by the web UI; observed in the live response) | live only | "Allow All" |
| `RuleNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 0 |
- **Source:** js/wireless_access.js:11-31, 476-485

<a id="ep-post-1-device-wifi-accesscontrol"></a>
#### `POST (_method=PUT) /1/Device/WiFi/AccessControl`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) (Wireless > Access Control)

- **Purpose** (wireless_access): Save filter mode and the full managed list.
- **Request format** (wireless_access): application/x-www-form-urlencoded: model=<JSON object>&csrf=<token>&_method=PUT (Status model.save('id',1) with postUrl)

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `blockType` | string | Allow All \| Allow Listed \| Block Listed | policy |
| `Rules_List` | array of objects |  | ENTIRE managed list (always sent, even if only blockType changed): {hostName (escape()'d, lower-case), macAddr (upper-case), managed:'YES', allowChange:true\|false, ...server keys, no id} |
| `id` | int | 1 | set by save('id',1) |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(any)` | JSON |  | success -> 'Your changes have been saved.'; error -> 'Saving failed.' |  |  |

- **Notes** (wireless_access): Nothing changed -> no request. Deleting an entry = sending the list without it.
- **Source:** js/wireless_access.js:42-44, 422-465

<a id="ep-get-1-device-wifi-accesscontrol-status"></a>
#### `GET /1/Device/WiFi/AccessControl/Status`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_access](fizz-cusadmin-pages-and-help.md#page-wireless_access) (Wireless > Access Control)

- **Purpose** (wireless_access): Current wireless filter mode.
- **Request format** (wireless_access): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `blockType` | string | Allow All \| Allow Listed \| Block Listed | filter policy | UI + live | "Allow All" |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |

- **Notes** (wireless_access): Single object (models[0]).
- **Source:** js/wireless_access.js:38-40, 471-475

<a id="ep-get-1-device-wifi-client"></a>
#### `GET /1/Device/WiFi/Client`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless)

- **Purpose** (status_wireless): Associated wireless stations (on 'Wireless Clients' click)
- **Request format** (status_wireless): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Client_List` | array |  | Wrapper key | UI code |  |
| `mac` | string |  | Station MAC | UI + live | ‹redacted› |
| `aid` | string |  | Association ID | UI + live | 1 |
| `rssi` | string/int |  | RSSI in dBm | UI + live | "-58" |
| `br` | string |  | Data rate | UI + live | "71M" |
| `pm` | string |  | PHY mode | UI + live | "IEEE80211_MODE_11NG_HT20" |
| `ch` | string |  | Channel | UI + live | "6" |
| `bw` | string |  | Bandwidth | UI + live | "20MHz" |
| `ClientNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 5 |
| `Client_List[].index` | int |  | (not used by the web UI; observed in the live response) | live only | 1 |
| `Client_List[].band` | str |  | (not used by the web UI; observed in the live response) | live only | "2.4G" |
| `Client_List[].ssid` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Client_List[].hostname` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

- **Notes** (status_wireless): On error the button is re-enabled after 5 s. If the list is non-empty, GET /1/Device/Hosts follows to resolve host names.
- **Source:** js/status_wireless.js:36-40,165-177

<a id="ep-get-1-device-wifi-client-ssids"></a>
#### `GET /1/Device/WiFi/Client/SSIDs`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): SSID list for the Wireless Clients modal.
- **Request format** (wireless_advanced): GET (only if the active band's wlsOnOff=='ON')

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `SSIDs_List` | array |  | SSIDs | UI code |  |
| `ssidName` | string |  | URI-encoded SSID | UI + live | ‹redacted› |
| `band` | string | 2.4G \| 5G | band (other bands removed client-side) | UI + live | "2.4G" |
| `SSIDNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
| `SSIDs_List[].id` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `SSIDs_List[].MeshEnable` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
- **Source:** js/wireless_advanced.js:28-32, 534-555

<a id="ep-get-1-device-wifi-client-radio"></a>
#### `GET /1/Device/WiFi/Client/{radio}`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Associated wireless stations of one radio.
- **Request format** (wireless_advanced): GET; {radio}=1 for 2.4G, 2 for 5G; fetched after Client/SSIDs succeeds

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Client_List` | array |  | stations | UI code |  |
| `ssid` | string |  | SSID the station is on (first SSID shown by default) | UI + live | ‹redacted› |
| `mac` | string |  | station MAC | UI + live | ‹redacted› |
| `hostname` | string |  | host name (overwritten from /1/Device/Hosts when MAC matches) | UI + live | ‹redacted› |
| `aid` | string |  | association id | UI + live | 1 |
| `rssi` | string |  | RSSI dBm | UI + live | "-58" |
| `br` | string |  | data rate | UI + live | "71M" |
| `pm` | string |  | PHY mode | UI + live | "IEEE80211_MODE_11NG_HT20" |
| `ch` | string |  | channel | UI + live | "6" |
| `bw` | string |  | bandwidth | UI + live | "20MHz" |
| `ClientNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | UI + live | 3 |
| `Client_List[].index` | int |  | (not used by the web UI; observed in the live response) | UI + live | 1 |
| `Client_List[].band` | str |  | (not used by the web UI; observed in the live response) | UI + live | "2.4G" |
| `SSIDNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
| `SSIDs_List[].id` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `SSIDs_List[].band` | str |  | (not used by the web UI; observed in the live response) | live only | "2.4G" |
| `SSIDs_List[].ssidName` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SSIDs_List[].MeshEnable` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
- **Source:** js/wireless_advanced.js:509-559, 593-604 (html template)

<a id="ep-get-1-device-wifi-download"></a>
#### `GET /1/Device/WiFi/Download`
**Kind:** download · **Read-safe:** yes · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): Download current guest login terms file.
- **Request format** (wireless_basic): plain browser navigation (anchor href), session cookie only

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(body)` | text file |  | terms & conditions text |  |  |

- **Notes** (wireless_basic): Portal mode only.
- **Source:** wireless_basic.html:1087

<a id="ep-get-1-device-wifi-guestssid"></a>
#### `GET /1/Device/WiFi/GuestSSID`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (status_wireless): Guest SSID settings
- **Purpose** (wireless_basic): Guest network settings.
- **Request format** (status_wireless): GET with _=<timestamp>
- **Request format** (wireless_basic): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `enable` | string | ON\|OFF | Guest Wi-Fi status | UI + live | "OFF" |
| `ssidName` | string |  | Guest SSID 2.4G (URI-encoded) | UI + live | ‹redacted› |
| `ssidName5G` | string |  | Guest SSID 5G (URI-encoded) | UI + live | ‹redacted› |
| `pswd` | string |  | Guest password (escape()-encoded) | UI + live | ‹redacted› |
| `adminGuestAccProvider` | string |  | Max guests (only in a commented-out row) | UI + live | "128" |
| `passMsoHidden` | string |  | '1' masks the password | UI + live | ‹redacted› |
| `portalmode` | string | ON \| OFF | captive portal mode; shows max-guests, background image, terms rows | UI + live | "OFF" |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |
| `bssid` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `bssid5G` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `allowmax` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `backimgbase64` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `vendorList` | str |  | (not used by the web UI; observed in the live response) | live only | "FIZ" |

- **Notes** (status_wireless): No listName; each returned element renders one guest block.
- **Notes** (wireless_basic): Single object (models[0]).
- **Source:** js/status_wireless.js:11-13,193,231-245; js/wireless_basic.js:46-48, 1399-1404

<a id="ep-post-1-device-wifi-guestssid-backimage"></a>
#### `POST /1/Device/WiFi/GuestSSID/BackImage`
**Kind:** upload · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): Upload new guest-login background image.
- **Request format** (wireless_basic): $.ajax POST application/x-www-form-urlencoded (jQuery default), NO csrf, NO _method: id=BkImageUpload&bkimage=<base64>

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | string | BkImageUpload | fixed operation id |
| `bkimage` | string | base64 JPEG without the 23-char 'data:image/jpeg;base64,' prefix; 410x200, quality 0.8; < 70KB | image data |

- **Notes** (wireless_basic): Client requires a chosen image file (MIME image/*); modal closes immediately after sending. Portal mode only.
- **Source:** js/wireless_basic.js:1096-1138 (updatecrop)

<a id="ep-get-1-device-wifi-radios"></a>
#### `GET /1/Device/WiFi/Radios`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (status_wireless): Per-radio status (fetched twice: by the basic-status view and by the 'advanced' view that renders the Wireless Clients button)
- **Purpose** (wireless_basic): Per-radio basic settings (one object per band).
- **Request format** (status_wireless): GET with _=<timestamp>
- **Request format** (wireless_basic): GET with jQuery cache-buster _=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Raidos_List` | array |  | Wrapper key (sic, misspelled listName) | UI code |  |
| `band` | string | '2.4G' \| '5G' | Radio band | UI + live | "2.4G" |
| `wlsOnOff` | string | ON\|OFF | Radio on/off | UI + live | "ON" |
| `wlsMode` | int | 0-11 | 802.11 mode code | UI + live | "3" |
| `supportedMode` | string |  | Supported mode letters (checked for 'b') | UI + live | "b,g,n" |
| `wlsChannel` | int | 0 = auto | Configured channel | UI + live | "6" |
| `wlsCurrentChannel` | int |  | Channel in use | UI + live | "6" |
| `n_bandwidth` | string | 20MHZ \| 20/40MHZ \| 40MHZ \| 80MHZ \| 160MHZ \| 80+80MHZ | channel width | UI + live | "20MHZ" |
| `wlsDfsOnOff` | string | ON \| OFF | DFS channels allowed (5G) | UI + live | "OFF" |
| `RegulatoryDomain` | string |  | regulatory domain; 'JP' changes channel lists (inferred: referenced in template, not defined anywhere else) | UI + live | ‹redacted› |
| `wlswpsOnOff` | string | ON \| OFF | WPS enabled on this radio | UI + live | "OFF" |
| `autoChannel` | string |  | client sets 'ON' when 160MHZ chosen (may be a server field) | UI + live | "OFF" |
| `MeshEnable` | string |  | '1' = mesh on, page becomes read-only | UI + live | "0" |
| `RadioNumberOfEntries` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Raidos_List[].vendor` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `Raidos_List[].wlsDcsOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `Raidos_List[].igmpSnoop` | str |  | (not used by the web UI; observed in the live response) | live only | "ON" |
| `Raidos_List[].Radio_URI` | str |  | (not used by the web UI; observed in the live response) | live only | "/1/Device/WiFi/Radios/1" |
| `Raidos_List[].ssid_list` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `Raidos_List[].wifiChip` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |

- **Notes** (status_wireless): The collection declares postUrl /1/Device/WiFi/Radios but this page never saves to it.
- **Notes** (wireless_basic): Polling: after render, if a radio is ON with wlsCurrentChannel==0, GET repeats every 6000 ms (global channelInterval) until both ON radios report a channel or the global counter n>3. Stopped on tab change/navigation.
- **Source:** js/status_wireless.js:2-5,191,201-208 and 23-28,96,98-103; js/wireless_basic.js:24-27, 1329-1345 (resetAll), 104 (channel poll), 1177 (refresh button)

<a id="ep-get-1-device-wifi-radios-atf"></a>
#### `GET /1/Device/WiFi/Radios/ATF`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) (hidden (intended: Wireless > ATF))

- **Purpose** (wireless_atf): Per-radio ATF state.
- **Request format** (wireless_atf): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `atfList` | array |  | per-band ATF objects | UI code |  |
| `band` | string | 2.4G \| 5G | band | UI + live | "2.4G" |
| `atfEnable` | string | Enabled \| Disabled | ATF on/off | UI + live | "Disabled" |
| `atfPolicy` | string | Restrict \| Fair | scheduler policy (UI hidden) | UI + live | null |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |
| `atfList[].wlsStatus` | str |  | (not used by the web UI; observed in the live response) | live only | "ON" |
| `atfList[].atftype` | null |  | (not used by the web UI; observed in the live response) | live only | null |
- **Source:** js/wireless_atf.js:8-11, 349-354

<a id="ep-post-1-device-wifi-radios-atf"></a>
#### `POST (_method=PUT) /1/Device/WiFi/Radios/ATF`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) (hidden (intended: Wireless > ATF))

- **Purpose** (wireless_atf): Save ATF enable state and SSID airtime allocation.
- **Request format** (wireless_atf): application/x-www-form-urlencoded: model=<JSON array>&csrf=<token>&_method=PUT (collection.sync('update'))

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `radioobject` | object |  | band, atfEnable, atfPolicy, MeshEnable, + client-added wifiChip |
| `SSIDobject` | object |  | band, ssid, ssidatf (string percent), backhaulEnable, ... |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(any)` | JSON |  | success -> refetch both lists |  |  |

- **Notes** (wireless_atf): No request when neither list changed ('Nothing changed.').
- **Source:** js/wireless_atf.js:5-7, 298-345

<a id="ep-get-1-device-wifi-radios-atfssid"></a>
#### `GET /1/Device/WiFi/Radios/ATFSSID`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_atf](fizz-cusadmin-pages-and-help.md#page-wireless_atf) (hidden (intended: Wireless > ATF))

- **Purpose** (wireless_atf): Per-SSID airtime percentages.
- **Request format** (wireless_atf): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `ssidList` | array |  | per-SSID entries | UI code |  |
| `band` | string | 2.4G \| 5G | band | UI + live | "2.4G" |
| `ssid` | string |  | SSID name (URI-encoded) | UI + live | ‹redacted› |
| `ssidatf` | string | 5-100 | airtime percent | UI + live | "" |
| `backhaulEnable` | string | 0 \| 1 | mtlk backhaul SSID present (5 SSIDs per band) | UI + live | "1" |
| `index` | string |  | ordering (referenced only in commented code) | UI + live | 0 |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |
| `ssidList[].wlsStatus` | null |  | (not used by the web UI; observed in the live response) | live only | null |
- **Source:** js/wireless_atf.js:12-15, 355-361

<a id="ep-get-1-device-wifi-radios-advanced"></a>
#### `GET /1/Device/WiFi/Radios/Advanced`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Advanced per-radio settings.
- **Request format** (wireless_advanced): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `Advanced_List` | array |  | one object per band | UI code |  |
| `band` | string | 2.4G \| 5G | band | UI + live | "2.4G" |
| `wlsOnOff` | string | ON \| OFF | radio enabled (gates buttons) | UI + live | "ON" |
| `showMSO` | string | 'true' \| other | show IGMP snooping, survey and clients rows | UI + live | "false" |
| `igmpSnoop` | string | ON \| OFF | IGMP snooping | UI + live | "ON" |
| `bandsteering` | string | ON \| OFF | band steering | UI + live | "OFF" |
| `hybrid` | string | ON \| OFF | hybrid band steering (models[0].hybrid = previous state) | UI + live | "OFF" |
| `hybridWebEnable` | string | ON \| OFF | offer Hybrid button | UI + live | "OFF" |
| `wlsDfsOnOff` | string | ON \| OFF | DFS channels | UI + live | "OFF" |
| `enable11R` | string | Enabled \| Disabled | 802.11r fast roaming | UI + live | "Disabled" |
| `n_bandwidth` | string |  | channel width (160MHZ forced to 80MHZ when DFS off) | UI + live | "20MHZ" |
| `ssidName` | string |  | URI-encoded SSID (used in a post-save alert that never triggers) | UI + live | ‹redacted› |
| `MeshEnable` | string |  | '1' = read-only | UI + live | "0" |
| `AdvancedNumberOfEntries` | int |  | (not used by the web UI; observed in the live response) | live only | 2 |
| `Advanced_List[].vendor` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `Advanced_List[].wlsDcsOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `Advanced_List[].wlsMode` | str |  | (not used by the web UI; observed in the live response) | live only | "3" |
| `Advanced_List[].supportedMode` | str |  | (not used by the web UI; observed in the live response) | live only | "b,g,n" |
| `Advanced_List[].wlsChannel` | str |  | (not used by the web UI; observed in the live response) | live only | "6" |
| `Advanced_List[].autoChannel` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `Advanced_List[].wlsCurrentChannel` | str |  | (not used by the web UI; observed in the live response) | live only | "6" |
| `Advanced_List[].wlswpsOnOff` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `Advanced_List[].Radio_URI` | str |  | (not used by the web UI; observed in the live response) | live only | "/1/Device/WiFi/Radios/1" |
| `Advanced_List[].ssid_list` | null |  | (not used by the web UI; observed in the live response) | live only | null |
| `Advanced_List[].RegulatoryDomain` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Advanced_List[].wifiChip` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `Advanced_List[].bgMode` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `Advanced_List[].n_coexistence` | str |  | (not used by the web UI; observed in the live response) | live only | "Disabled" |
| `Advanced_List[].n_OperatingMode` | str |  | (not used by the web UI; observed in the live response) | live only | "Green Field" |
| `Advanced_List[].n_GuardInterval` | str |  | (not used by the web UI; observed in the live response) | live only | "Long" |
| `Advanced_List[].n_mcs` | str |  | (not used by the web UI; observed in the live response) | live only | "0" |
| `Advanced_List[].n_rdg` | str |  | (not used by the web UI; observed in the live response) | live only | "Disabled" |
| `Advanced_List[].n_amsdu` | str |  | (not used by the web UI; observed in the live response) | live only | "Enabled" |
| `Advanced_List[].n_autoba` | str |  | (not used by the web UI; observed in the live response) | live only | "Enabled" |
| `Advanced_List[].n_badecline` | str |  | (not used by the web UI; observed in the live response) | live only | "Disabled" |
| `Advanced_List[].tx_stream` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `Advanced_List[].rx_stream` | str |  | (not used by the web UI; observed in the live response) | live only | "" |
| `Advanced_List[].ssidRepeate` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
- **Source:** js/wireless_advanced.js:10-15, 403-412, 432

<a id="ep-post-1-device-wifi-radios-advanced"></a>
#### `POST (_method=PUT) /1/Device/WiFi/Radios/Advanced`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Save advanced settings for both radios.
- **Request format** (wireless_advanced): application/x-www-form-urlencoded: model=<JSON array>&csrf=<token>&_method=PUT (collection.sync('update'))

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[].igmpSnoop` | string | ON \| OFF | IGMP snooping |
| `model[].bandsteering/hybrid` | string | ON \| OFF | band steering mode (same on both objects) |
| `model[].wlsDfsOnOff` | string | ON \| OFF | DFS (5G object) |
| `model[].enable11R` | string | Enabled \| Disabled | 802.11r (same on both) |
| `model[].n_bandwidth` | string |  | possibly downgraded 160MHZ->80MHZ |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(any)` | JSON |  | success -> re-GET; error -> 'Saving failed.' (model 'error' event would show responseText) |  |  |

- **Notes** (wireless_advanced): No request if nothing changed ('Nothing changed.'). Hybrid band-steering transitions reboot the gateway (per modal text). Band-steering changes rewrite SSIDs (5G SSID becomes '<ssid>-5G' when disabled).
- **Source:** js/wireless_advanced.js:413-444

<a id="ep-get-1-device-wifi-radios-survey"></a>
#### `GET /1/Device/WiFi/Radios/Survey`
**Kind:** read · **Read-safe:** no — side effects / secrets · **Live:** — · **Pages:** [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless), [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (status_wireless): Wi-Fi site survey (neighbouring APs). Dead code on this page: no trigger element exists in status_wireless.html.
- **Purpose** (admin_diag): Read the survey result or its running state
- **Request format** (status_wireless): GET with _=<timestamp>
- **Request format** (admin_diag): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `APs_List` | array |  | Wrapper key |  |  |
| `wlsChannel` | string |  | Channel |  |  |
| `ssidName` | string |  | SSID (escape()-encoded) |  |  |
| `bssid` | string |  | BSSID |  |  |
| `security` | string |  | Security |  |  |
| `signal` | string |  | Signal in dBm |  |  |
| `wmode` | string |  | Wireless mode |  |  |
| `wps` | string |  | WPS |  |  |
| `extch,nt` | string |  | Extension channel / network type (commented out in template) |  |  |
| `[].text` | string | InRunning | 'InRunning' while the scan is in progress |  |  |
| `[].wlsChannel` | string\|number |  | Channel |  |  |
| `[].ssidName` | string (JS-escape()d) |  | SSID. The client runs unescape() on it. |  |  |
| `[].bssid` | string |  | BSSID MAC |  |  |
| `[].security` | string |  | Security mode |  |  |
| `[].signal` | string\|number |  | Signal in % |  |  |
| `[].wmode` | string |  | Wireless mode |  |  |
| `[].wps` | string |  | WPS support |  |  |
| `[].extch/[].nt` | string |  | Present in a commented-out template only |  |  |

- **Notes** (status_wireless): Likely starts a radio scan on the device, so it is not marked read-safe. Buttons are re-enabled 5 s after the result. The working survey UI is in admin_diag / wireless_advanced (other groups), which also POST to /1/Device/WiFi/Radios/Survey[/1|/2].
- **Notes** (admin_diag): The collection uses listName 'APs_List', so the payload is likely {"APs_List":[...]} (see openQuestions). On a failed GET the client re-polls without a limit.
- **Source:** js/status_wireless.js:30-34,116-130,104-115; js/admin_diag.js:10-14 (listName 'APs_List'), :61-97, :146-156 (html template)

<a id="ep-post-1-device-wifi-radios-survey"></a>
#### `POST (_method=PUT) /1/Device/WiFi/Radios/Survey`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_diag](fizz-cusadmin-pages-and-help.md#page-admin_diag) (Admin > Diagnostics)

- **Purpose** (admin_diag): Start a Wi-Fi site survey (neighbouring AP scan)
- **Request format** (admin_diag): model={"id":1}&csrf=<token>&_method=PUT

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `id` | number |  | Always 1 |

- **Notes** (admin_diag): On success the client sets loopMax=80, opens #SurveyModal with a spinner, and polls the GET below every 3000 ms (about 240 s maximum). Refresh (#btnRefresh) repeats the POST.
- **Source:** js/admin_diag.js:335-358

<a id="ep-get-1-device-wifi-radios-survey-radio"></a>
#### `GET /1/Device/WiFi/Radios/Survey/{radio}`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Survey results / progress.
- **Request format** (wireless_advanced): GET; {radio}=1|2

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `APs_List` | array |  | neighbour APs |  |  |
| `text` | string | 'InRunning' while scanning | models[0].text != 'InRunning' => results final |  |  |
| `wlsChannel` | string |  | channel |  |  |
| `ssidName` | string |  | SSID (URI-encoded for qca chips, else escape()-encoded) |  |  |
| `bssid` | string |  | BSSID |  |  |
| `security` | string |  | security |  |  |
| `signal` | string/int |  | RSSI dBm |  |  |
| `wmode` | string |  | PHY mode |  |  |
| `wps` | string |  | WPS support |  |  |
| `extch/nt` | string |  | referenced inside an HTML comment of the template (still evaluated by underscore), so present in response |  |  |

- **Notes** (wireless_advanced): Polled every 3000 ms (setTimeout, global updateHdlSurvey) up to loopMax=50 (~150 s) until text != 'InRunning'; errors also retry. Assumed side-effect free (scan is started by the POST) - see openQuestions.
- **Source:** js/wireless_advanced.js:49-85, 459-460

<a id="ep-post-1-device-wifi-radios-survey-radio"></a>
#### `POST (_method=PUT) /1/Device/WiFi/Radios/Survey/{radio}`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Start a Wi-Fi site survey (neighbour AP scan) on one radio.
- **Request format** (wireless_advanced): application/x-www-form-urlencoded: model={"id":1}&csrf=<token>&_method=PUT; {radio}=1 for 2.4G, 2 for 5G (active tab)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(any)` | JSON |  | ignored; error -> 'Saving failed.' |  |  |

- **Notes** (wireless_advanced): Scanning may momentarily disturb the radio. On success the client polls GET of the same URL.
- **Source:** js/wireless_advanced.js:445-471

<a id="ep-get-1-device-wifi-ssids"></a>
#### `GET /1/Device/WiFi/SSIDs`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [status_overview](fizz-cusadmin-pages-and-help.md#page-status_overview) (Status > Overview), [status_wireless](fizz-cusadmin-pages-and-help.md#page-status_wireless) (Status > Wireless), [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (status_overview): SSID list; overview shows the entries with id==1 (primary 2.4G) and id==2 (primary 5G)
- **Purpose** (status_wireless): All SSIDs (sorted client-side 2.4G then 5G; the client overwrites the 'id' field with a running counter for display)
- **Purpose** (wireless_basic): All SSIDs (both bands) with security settings.
- **Request format** (status_overview): GET with _=<timestamp>
- **Request format** (wireless_basic): GET (fetched after Radios succeeds)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `SSIDs_List` | array |  | Wrapper key (listName) | UI code |  |
| `SSIDs_List[].id` | int | 1 = primary 2.4G, 2 = primary 5G (others: secondary/guest) | SSID index | UI + live | "1" |
| `SSIDs_List[].band` | string | '2.4G' \| '5G' | Band | UI + live | "2.4G" |
| `SSIDs_List[].ssidName` | string |  | SSID, URL-escaped | UI + live | ‹redacted› |
| `SSIDs_List[].enable` | string | ON\|OFF | SSID enabled | UI + live | "ON" |
| `SSIDs_List[].wlsEnable` | string | ON\|OFF | Radio enabled | UI + live | "ON" |
| `SSIDs_List[].visible` | string | ON\|OFF | Broadcast SSID | UI + live | "ON" |
| `SSIDs_List[].securityMode` | int | 0-22 (see uiFields) | Combined security code | UI + live | "21" |
| `SSIDs_List[].SecuMode` | int | 0 open, 1 WEP, 2-5 WPA variants; 3 = EAP/enterprise per template | Security family | UI + live | "4" |
| `SSIDs_List[].authMode` | int | <=1 open/WEP, 2 WPA, 3 WPA2, 4 WPA/WPA2, 9 WPA3, 10 WPA2/WPA3 | Auth mode | UI + live | "9" |
| `SSIDs_List[].encryptType` | int | 0 none, 2 TKIP, 3 AES, 4 TKIP/AES | Cipher | UI + live | "3" |
| `SSIDs_List[].hiddenWepAtkip` | string |  | 'Hidden' hides TKIP in mixed-mode labels | UI + live | ‹redacted› |
| `SSIDs_List[].wepKey1..wepKey4` | string |  | WEP keys | UI code |  |
| `SSIDs_List[].txKey` | string | '1'-'4' | Active WEP key index | UI + live | ‹redacted› |
| `SSIDs_List[].passPhrase` | string |  | WPA passphrase, escape()-encoded; returned in clear text | UI + live | ‹redacted› |
| `SSIDs_List[].passMsoHidden` | string |  | '1' = mask the key in the GUI | UI + live | ‹redacted› |
| `SSIDs_List[].wmm` | string | ON\|OFF | WMM | UI + live | "ON" |
| `SSIDs_List[]` | array |  | Fields as in Status > Overview: band, ssidName (URI-encoded), enable, wlsEnable, visible, wmm, SecuMode, authMode, encryptType, wepKey1-4, txKey, passPhrase, passMsoHidden, id | UI code |  |
| `id` | string/int | 1=2.4G primary, 2=5G primary, 3=2.4G secondary, 4=5G secondary, 5+ multiple | SSID index | UI code |  |
| `band` | string | 2.4G \| 5G | band of SSID | UI code |  |
| `ifName` | string |  | interface name; ath8/ath9 skipped in per-radio duplicate check | UI + live | ‹redacted› |
| `ssidName` | string |  | SSID, encodeURIComponent-encoded | UI code |  |
| `enable` | string | ON \| OFF | SSID enabled | UI code |  |
| `visible` | string | ON \| OFF | broadcast SSID | UI code |  |
| `wmm` | string | ON \| OFF | WMM | UI code |  |
| `SecuMode` | int/string | 0 open, 1 WEP, 2 WPA/WPA2-PSK, 3 WPA-Enterprise, 4 WPA3-PSK, 5 WPA2/WPA3-PSK | security family | UI code |  |
| `authMode` | int/string | 0 open, 1 shared(WEP), 2 WPA-PSK, 3 WPA2-PSK, 4 WPA/WPA2 auto, 5 WPA, 6 WPA2, 9 WPA3-PSK, 10 WPA2-WPA3-PSK | authentication | UI code |  |
| `encryptType` | int/string | 0 none, 2 TKIP, 3 AES, 4 TKIP/AES, 5 WEP64, 6 WEP128 (1 also treated as non-WPS) | cipher | UI code |  |
| `securityMode` | string |  | server-side combined security code; '21' treated as WPA3 (blocks WPS) | UI code |  |
| `passPhrase` | string |  | PSK, JS escape()-encoded (sensitive) | UI code |  |
| `defaultKey` | string |  | factory PSK used when passphrase empty (sensitive) | UI + live | ‹redacted› |
| `passMsoHidden` | string |  | '1' renders password inputs as type=password | UI code |  |
| `bandsteer` | string | ON \| OFF | band steering active (primary SSIDs mirrored) | UI + live | "OFF" |
| `wlswpsOnOff` | string | ON \| OFF | WPS state of this SSID's radio | UI + live | "OFF" |
| `wlsEnable` | string | ON \| OFF | radio state mirror (read-only; stripped before save) | UI code |  |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |
| `authServerAddress/authServerPort/authServerSecret/maxInactiveTime,wepKey1-4/txKey` | string |  | legacy enterprise/WEP fields, only used by dead code | UI code |  |
| `SSIDNumberOfEntries` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SSIDs_List[].bssid` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SSIDs_List[].radio` | str |  | (not used by the web UI; observed in the live response) | live only | "1" |
| `SSIDs_List[].SSID_URI` | str |  | (not used by the web UI; observed in the live response) | live only | ‹redacted› |
| `SSIDs_List[].primary` | str |  | (not used by the web UI; observed in the live response) | live only | "YES" |
| `Guests_List[].relate` | str |  | (not used by the web UI; observed in the live response) | live only | "ath0" |

- **Notes** (status_overview): Returns Wi-Fi passphrases in clear text.
- **Notes** (status_wireless): Exposes passphrases in clear text
- **Notes** (wireless_basic): Response contains Wi-Fi keys. Client adds isPriSsid, hiddenWepAtkip, wmmDisable, active, wlsEnable (removed before save).
- **Source:** js/status_overview.js:7-10,22,65-74; status_overview.html:124-246; js/status_wireless.js:6-9,192,209-230; js/wireless_basic.js:29-39, 1346-1390

<a id="ep-post-1-device-wifi-save"></a>
#### `POST (_method=PUT) /1/Device/WiFi/Save`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

> ⚠️ Applies Wi-Fi changes (can disconnect wireless clients)

- **Purpose** (wireless_basic): Apply all Basic/SSID/Guest changes in one batch.
- **Request format** (wireless_basic): application/x-www-form-urlencoded: model=<JSON array>&csrf=<#csrf_token>&_method=PUT, header X-HTTP-Method-Override: PUT (Backbone collection.sync('update'))

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `SSIDobjectkeys` | object |  | id, band, ifName, ssidName (encodeURIComponent), enable, visible, wmm, SecuMode, authMode, encryptType, securityMode, passPhrase (escape()), defaultKey, passMsoHidden, bandsteer, wlswpsOnOff, MeshEnable (+ any other server keys echoed back) |
| `Guestobjectkeys` | object |  | enable, ssidName, ssidName5G, pswd (escape()), passMsoHidden, portalmode, adminGuestAccProvider, MeshEnable |
| `Radioobjectkeys` | object |  | band, wlsOnOff, wlsMode, supportedMode, n_bandwidth, wlsChannel, wlsCurrentChannel, wlsDfsOnOff, RegulatoryDomain, wlswpsOnOff, channelauto, MeshEnable, ... |

- **Notes** (wireless_basic): Client-side preconditions: no visible .help error text ('There are some unexcepted settings in webpage !'); unless deployment CABLEONE or CODA-5519, SSID list index 2 with id '3' must not have enable=='ON' ('EasyConnection can't be enable.'); duplicate-SSID check: if ssidRepeat (from /1/Device/CM/Version) == 0 every SSID name must be unique across all SSIDs and differ from guest ssidName/ssidName5G (bandsteer primary pair excepted) -> 'Repeated SSID name is invalid.'; otherwise uniqueness only within the same band (ifName ath8/ath9 ignored) and vs the same-band guest SSID -> 'Repeated SSID name on the same WiFi radio is invalid.' Nothing changed -> 'Nothing changed.' (no request). On success the page re-GETs Radios, SSIDs, WPS, GuestSSID and shows 'Your changes have been saved.' once all 4 return (checked every 100 ms). WPS on/off is persisted through the SSID object's wlswpsOnOff (radio clone is pre-updated). Radio on/off and channel changes may briefly drop Wi-Fi. If a Radios/GuestSSID object shared an id with a changed SSID, Backbone would drop it from the batch (see openQuestions).
- **Source:** js/wireless_basic.js:20-22, 1189-1325 (saveChanges), 1310 (sync)

<a id="ep-post-1-device-wifi-termsupload"></a>
#### `POST /1/Device/WiFi/TermsUpload`
**Kind:** upload · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): Upload guest captive-portal terms & conditions text file (overwrites current).
- **Request format** (wireless_basic): multipart/form-data via hidden form + iframe (no XHR, no csrf, no _method). Parts: hidden field 'file'='[object HTMLInputElement]' (data:{file:file} resolves the global named element #file), then the file part 'file' (filename *.txt).

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `file` | file (text/plain) | *.txt, < 4096 bytes | terms text |
| `file(hiddentext)` | string | '[object HTMLInputElement]' | artifact of data:{file:file}; server presumably ignores |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `error` | int | 0 success \| 1 file too big | result; read from iframe body innerHTML and JSON.parse'd |  |  |

- **Notes** (wireless_basic): Only reachable when portalmode=='ON'.
- **Source:** js/wireless_basic.js:732-777, lib/ajaxfileupload.js:22-46,49-151

<a id="ep-get-1-device-wifi-wps"></a>
#### `GET /1/Device/WiFi/WPS`
**Kind:** read · **Read-safe:** yes · **Live:** ✅ errCode 000 · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): WPS session state.
- **Request format** (wireless_basic): GET

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `wlsWpsMethod` | string | PushButton \| PIN | selected method | UI + live | "PushButton" |
| `wlsWpsClientPin` | string |  | client PIN | UI + live | "00000000" |
| `wlsWpsStatus` | string | Not Used \| In Progress \| Success \| Failed | session status | UI + live | "Not Used" |
| `wlsWpsTimeElapsed` | string/int |  | seconds since start (0-120) | UI + live | "0" |
| `wlswpsOnOff` | string | ON \| OFF | WPS enabled | UI + live | "OFF" |
| `wlsWpsConfigured/wlsWpsConfigured5g` | string |  | WPS configured state (only in dead template code; 'N/A' hides 5G row) | UI code |  |
| `MeshEnable` | string |  | '1' = read-only | UI code |  |
| `enabled` | str |  | (not used by the web UI; observed in the live response) | live only | "OFF" |
| `status` | str |  | (not used by the web UI; observed in the live response) | live only | "Disable" |

- **Notes** (wireless_basic): Single object (collection without listName; client uses models[0]). Polled every 5000 ms (global wpsInterval) while the WPS tab is active; re-render when status/onoff changes or status is 'In Progress'.
- **Source:** js/wireless_basic.js:41-44, 91-100 (wpsFun), 1393-1398, 1431-1432

<a id="ep-post-1-device-wifi-wps"></a>
#### `POST (_method=PUT) /1/Device/WiFi/WPS`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): Start a WPS session (PBC or PIN).
- **Request format** (wireless_basic): application/x-www-form-urlencoded: model=<JSON object>&csrf=<token>&_method=PUT (model.save('id','1'); URL from collection.postUrl/urlRoot)

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `wlsWpsMethod` | string | PushButton \| PIN | WPS method |
| `wlsWpsClientPin` | string | 4 or 8 digits, checksum-valid, not 0000/00000000 | client PIN (PIN method) |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(anyWPSobjectkeys)` | object |  | merged into the model by Backbone on success |  |  |

- **Notes** (wireless_basic): Only enabled when wlswpsOnOff=='ON' and wlsWpsStatus=='Not Used'. On success the client sets wlsWpsStatus='In Progress', wlsWpsTimeElapsed=0, disables buttons, runs a 1 s progress timer and keeps polling GET /1/Device/WiFi/WPS every 5 s. Starts a real WPS pairing window (~120 s).
- **Source:** js/wireless_basic.js:873-893 (startWps), html wireless_basic.html:865-948

### Guest portal (legacy)
<a id="ep-get-app-controllers-guest-terms-php"></a>
#### `GET /app/controllers/guest_terms.php`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) (hidden - standalone captive-portal page for the Guest Wi-Fi SSID (guest_login.html))

- **Purpose** (guest_login): Guest Wi-Fi terms and conditions text
- **Request format** (guest_login): $.ajax GET, dataType text, no parameters

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(body)` | text |  | Terms text, wrapped in <pre> |  |  |

- **Notes** (guest_login): The absolute path depends on where the portal page is served. Admin side: wireless_basic.js uses 'guest/app/controllers/guest_terms.php?id=Image' (background image, base64) and POST /1/Device/WiFi/TermsUpload.
- **Source:** guest_login.html:50-61

<a id="ep-get-webpages-guest-app-controllers-guest-terms-php"></a>
#### `GET /webpages/guest/app/controllers/guest_terms.php`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [wireless_basic](fizz-cusadmin-pages-and-help.md#page-wireless_basic) (Wireless > Basic Settings)

- **Purpose** (wireless_basic): Fetch current guest-login background image for preview.
- **Query:** `?id=Image`
- **Request format** (wireless_basic): $.ajax GET, dataType text; RELATIVE URL -> resolves against the index page, i.e. /webpages/guest/app/controllers/guest_terms.php?id=Image&_=<ts> if the UI is served at /webpages/index.html

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(body)` | string |  | base64 JPEG data (client prefixes 'data:image/jpeg;base64,') |  |  |

- **Notes** (wireless_basic): Called when the 'Configuration' button opens the crop modal. guest_login.html uses ../app/controllers/guest_terms.php (no id) for the terms text, so the absolute location is ambiguous.
- **Source:** js/wireless_basic.js:1047-1056

### Legacy ASP / goform
<a id="ep-get-data-getadminac-asp"></a>
#### `GET /data/getAdminAc.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) (hidden (intended Admin > Remote Management))

- **Purpose** (admin_remote): Read the HTTP/HTTPS remote-access state and ports
- **Request format** (admin_remote): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].HttpRuleOnOff` | string | ON\|OFF | WAN HTTP management on/off |  |  |
| `[].HttpPort` | number\|string |  | WAN HTTP port |  |  |
| `[].HttpsRuleOnOff` | string | ON\|OFF | WAN HTTPS management on/off |  |  |
| `[].HttpsPort` | number\|string |  | WAN HTTPS port |  |  |

- **Notes** (admin_remote): Legacy endpoint. It may be absent on 7.3.5.1.2b21 because the page is hidden on Fizz.
- **Source:** js/admin_remote.js:8-12, :368-372

<a id="ep-get-data-getdocsis-asp"></a>
#### `GET /data/getDocsis.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [advanced_docsis](fizz-cusadmin-pages-and-help.md#page-advanced_docsis) (Advanced > Docsis (hidden on Fizz))

- **Purpose** (advanced_docsis): Current DOCSIS mode
- **Request format** (advanced_docsis): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `DocsisModeInfo` | string | 'Enabled' (3.1) \| 'Disabled' (3.0) | DOCSIS 3.1 enabled? |  |  |

- **Notes** (advanced_docsis): Legacy .asp endpoint; collection without listName, models[0] used
- **Source:** js/advanced_docsis.js:4-8,83-91

<a id="ep-get-data-getremoteallowallstatus-asp"></a>
#### `GET /data/getRemoteAllowAllStatus.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) (hidden (intended Admin > Remote Management))

- **Purpose** (admin_remote): Read whether any remote host is allowed
- **Request format** (admin_remote): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].allowAll` | string | Enabled\|Disabled | Allow any host |  |  |

- **Notes** (admin_remote): Legacy endpoint
- **Source:** js/admin_remote.js:14-18, :363-367

<a id="ep-get-data-getremotelist-asp"></a>
#### `GET /data/getRemoteList.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) (hidden (intended Admin > Remote Management))

- **Purpose** (admin_remote): Read the remote IP allow ranges
- **Request format** (admin_remote): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].ipStart` | IPv4 string |  | Range start |  |  |
| `[].ipEndAddr` | IPv4 string |  | Range end |  |  |

- **Notes** (admin_remote): Legacy endpoint
- **Source:** js/admin_remote.js:20-24, :373-377

<a id="ep-get-data-getspeedtestresult-asp"></a>
#### `GET /data/getSpeedTestResult.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [advanced_speedtest](fizz-cusadmin-pages-and-help.md#page-advanced_speedtest) (Advanced > Speed Test (hidden on Fizz))

- **Purpose** (advanced_speedtest): Poll speed-test progress/result
- **Request format** (advanced_speedtest): GET with _=<timestamp>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `speedResult` | string |  | Progress/result text; lines separated by '#'; finished when it contains 'Upload speed:' |  |  |

- **Notes** (advanced_speedtest): Fetched right after start, then every 5 s via setTimeout, for up to about 101 iterations (countloop<=100), i.e. about 8.5 min. Stops when countloop>=2 and speedResult contains 'Upload speed:'. Also fetched by the (unbound) #cancel handler.
- **Source:** js/advanced_speedtest.js:22-25,32-53,140

<a id="ep-get-data-mta-diagnostics-asp"></a>
#### `GET /data/mta_diagnostics.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [mta_diagnostics](fizz-cusadmin-pages-and-help.md#page-mta_diagnostics) (hidden (intended: MTA > Diagnostics))

- **Purpose** (mta_diagnostics): Line diagnostics results.
- **Request format** (mta_diagnostics): GET (absolute path, outside /1/Device API)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `HazardP` | string |  | hazardous potential test result |  |  |
| `ForeignEMF` | string |  | foreign EMF test result |  |  |
| `ResistiveF` | string |  | resistive faults result |  |  |
| `RecOffHook` | string |  | receiver off-hook result |  |  |
| `RingerE` | string |  | ringer equivalency result |  |  |

- **Notes** (mta_diagnostics): Each returned model appends one block. Legacy ASP endpoint, possibly 404 on this firmware. postUrl '/data/mta_diagnostics.asp' is declared but never used (no POST is sent). Assumed read-only from the code; whether the server runs tests on GET is unknown.
- **Source:** js/mta_diagnostics.js:7-11, 31; mta_diagnostics.html:14-50

<a id="ep-post-goform-basic"></a>
#### `POST /goform/Basic`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_docsis](fizz-cusadmin-pages-and-help.md#page-advanced_docsis) (Advanced > Docsis (hidden on Fizz))

- **Purpose** (advanced_docsis): Set DOCSIS mode (modem reboots)
- **Request format** (advanced_docsis): form: model=<JSON of getDocsis model incl. changed DocsisModeInfo and "Capability":"1">&csrf=<token> (plus _method=PUT and X-HTTP-Method-Override only if the model has an 'id')

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `DocsisModeInfo` | string | 'Enabled' = DOCSIS 3.1, 'Disabled' = DOCSIS 3.0 | Target mode |
| `Capability` | string | '1' | Always set to '1' by save('Capability','1'); probably selects the sub-handler of /goform/Basic |

- **Notes** (advanced_docsis): Not sent if the value is unchanged ('Nothing changed.'). Pending text: 'Saving changes, please wait...'. Success: 'Your changes have been saved. modem will reboot, please wait...' -> DEVICE REBOOT. Error: 'Saving failed.' Bug: the error handler re-enables #btnSaveAll, so #btnApply stays disabled after a failure.
- **Source:** js/advanced_docsis.js:60-79 (postUrl at :7)

<a id="ep-post-goform-guestlogin"></a>
#### `POST /goform/GuestLogin`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) (hidden - standalone captive-portal page for the Guest Wi-Fi SSID (guest_login.html))

- **Purpose** (guest_login): Authenticate a guest Wi-Fi client to get Internet access
- **Request format** (guest_login): form: guest_password=<escape(password)> (escape()d, then URL-encoded again by jQuery); no csrf

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `guest_password` | string | up to 32 chars | Guest network password |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(body)` | text |  | Whitespace stripped. '1' = success ('SUCCESS', then location.replace('/') after 3 s); '-1' = 'Wrong password.'; anything else = 'Only allow DHCP client to use this wireless.' |  |  |
- **Source:** guest_login.html:103-133

<a id="ep-post-goform-remotelistcollection"></a>
#### `POST (_method=PUT) /goform/RemoteListCollection`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [admin_remote](fizz-cusadmin-pages-and-help.md#page-admin_remote) (hidden (intended Admin > Remote Management))

- **Purpose** (admin_remote): Save every changed part of the page in one batched request
- **Request format** (admin_remote): POST form-urlencoded: model=<JSON array>&csrf=<token>&_method=PUT, header X-HTTP-Method-Override: PUT. The URL is RemoteInfoList.postUrl because the collection itself is synced.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `model[](ACobject,onlyifchanged)` | object |  | {HttpRuleOnOff, HttpPort, HttpsRuleOnOff, HttpsPort, ...other attrs from GET} |
| `model[](allow-allobject,onlyifchanged)` | object |  | {allowAll:'Enabled'\|'Disabled', ...} |
| `model[](rangeobjects,allofthem,onlyiftherangelistchanged)` | object |  | {ipStart, ipEndAddr, ...} |

- **Notes** (admin_remote): The response body is not inspected; success simply shows 'Your changes have been saved.' AcInfoList and RemoteAllowAllInfoList declare postUrl '/goform/RemoteManage', but the code never uses it. If you delete all ranges, no range objects are sent, so the deletion may not persist. The Remove button calls model.destroy(): when a range model has an 'id' attribute this sends POST /goform/RemoteListCollection with _method=DELETE and model=<range JSON> (js:166-172). Otherwise the removal is client-side only.
- **Source:** js/admin_remote.js:293-360 (saveList.sync('update', saveList))

<a id="ep-post-goform-speedtest"></a>
#### `POST /goform/SpeedTest`
**Kind:** action · **Read-safe:** no (write) · **Live:** — · **Pages:** [advanced_speedtest](fizz-cusadmin-pages-and-help.md#page-advanced_speedtest) (Advanced > Speed Test (hidden on Fizz))

- **Purpose** (advanced_speedtest): Start a WAN speed test
- **Request format** (advanced_speedtest): form: model={"speedtestIsts":"<server or empty>","speedTest":"1"}&csrf=<token> (new model, so a create: no _method)

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `speedtestIsts` | string | free text | Ookla server (domain or IP); '' = auto-select |
| `speedTest` | string | '1' | Start trigger |

- **Notes** (advanced_speedtest): Generates WAN traffic. On success: the button shows 'Testing', polling of /data/getSpeedTestResult.asp starts. On error: alert 'Speed test failed: ' + responseText. Possibly dead code (see description).
- **Source:** js/advanced_speedtest.js:17-20,132-149

<a id="ep-post-goform-urlblock"></a>
#### `POST /goform/UrlBlock`
**Kind:** session · **Read-safe:** no (write) · **Live:** — · **Pages:** [url_block](fizz-cusadmin-pages-and-help.md#page-url_block) (hidden - standalone blocked-URL page (url_block.html), shown when parental control blocks a site)

- **Purpose** (url_block): Enter the parental-control password to get temporary (1 h) access to a blocked URL
- **Request format** (url_block): form: redirect_url=<text after the first '=' in location.search>&urlblock_password=<password>; no csrf

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `redirect_url` | string |  | Blocked host/URL (without scheme) taken from the page's query string |
| `urlblock_password` | string |  | Parental control password (maxlength 64 in the commented-out input) |

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `(body)` | text |  | Whitespace stripped. '-2' 'Invalid Request.' then goes to '/'; '-1' 'Wrong password.'; '0' 'Max pass licence exceeded, please try later.'; '1' 'You have been granted 1 hour internet access' then goes to http://<redirect_url> after 1 s; '<N>seconds' 'Your 1 hour pass licence remains <N> Seconds.' |  |  |

- **Notes** (url_block): Not reachable from the UI in this firmware (button commented out)
- **Source:** url_block.html:73-92

<a id="ep-get-webpages-data-getwmminfo-asp"></a>
#### `GET /webpages/data/getWmminfo.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [wireless_advanced](fizz-cusadmin-pages-and-help.md#page-wireless_advanced) (Wireless > Advanced)

- **Purpose** (wireless_advanced): Legacy WMM parameter read (dead UI).
- **Query:** `?radio={0|1}`
- **Request format** (wireless_advanced): GET, relative URL (-> /webpages/data/getWmminfo.asp?radio=0 for 2.4G, 1 for 5G); collection default URL is /data/getWmminfo.asp

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `ap_aifsn0-3,ap_cwmin0-3,ap_cwmax0-3,ap_txop0-3,n_acm0-3,n_ackPolicy0-3,st_aifsn0-3,st_cwmin0-3,st_cwmax0-3,st_txop0-3,sn_acm0-3` | string |  | WMM AC parameters for AP and station (AC_BE, AC_BK, AC_VI, AC_VO) |  |  |

- **Notes** (wireless_advanced): The button that calls it is inside if(0); likely absent on this firmware. The matching save (wmmsaveChanges: model.save('wlswmmInfo', 0|1)) has no postUrl/urlRoot so Backbone.sync throws 'A "url" property or function must be specified' - no request is ever sent.
- **Source:** js/wireless_advanced.js:34-37, 580-589

<a id="ep-get-webpages-data-system-model-asp"></a>
#### `GET /webpages/data/system_model.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [guest_login](fizz-cusadmin-pages-and-help.md#page-guest_login) (hidden - standalone captive-portal page for the Guest Wi-Fi SSID (guest_login.html))

- **Purpose** (guest_login): Model name for the document title
- **Request format** (guest_login): $.getJSON, synchronous ($.ajaxSettings.async=false)

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `modelName` | string |  | Model name |  |  |
- **Source:** guest_login.html:65-69

<a id="ep-get-webpages-data-user-type-asp"></a>
#### `GET /webpages/data/user_type.asp`
**Kind:** read · **Read-safe:** yes · **Live:** — · **Pages:** [url_block](fizz-cusadmin-pages-and-help.md#page-url_block) (hidden - standalone blocked-URL page (url_block.html), shown when parental control blocks a site)

- **Purpose** (url_block): Whether parental-control password override is offered
- **Request format** (url_block): $.getJSON

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `pc_password` | string |  | '0' = no override password (hides the password UI) |  |  |
- **Source:** url_block.html:40-48

<a id="ep-get-webpages-data-vpn-asp"></a>
#### `GET /webpages/data/vpn.asp`
**Kind:** read · **Read-safe:** no — side effects / secrets · **Live:** — · **Pages:** [security_vpn](fizz-cusadmin-pages-and-help.md#page-security_vpn) (hidden (intended Security > VPN))

- **Purpose** (security_vpn): Read the VPN client config
- **Request format** (security_vpn): GET ?_=<ts>

**Response fields** (besides `errCode`/`errMsg`)

| Field | Type | Values | Meaning | Source | Live example |
|---|---|---|---|---|---|
| `[].vpnconnecttype` | string | 0\|1\|2 | VPN type |  |  |
| `[].ipsec` | string | Enabled\|Disabled | IPSec enable |  |  |
| `[].prekey` | string |  | IPSec pre-shared key (secret) |  |  |
| `[].vpnL2tpAddrtype/l2tpaddr/l2tpdomain` | string |  | L2TP server |  |  |
| `[].vpnpptpAddrtype/pptpaddr/pptpdomain` | string |  | PPTP server |  |  |
| `[].vpnusername/vpnpassword` | string |  | VPN credentials (secret) |  |  |
| `[].lanif` | string | Enabled\|Disabled | NAT enable |  |  |
| `[].interface` | string |  | 3-char bitmap |  |  |

- **Notes** (security_vpn): readSafe=false only because the response would contain the VPN password and PSK. Legacy endpoint, hidden page.
- **Source:** js/security_vpn.js:15-25, :94, :114-121, :206-208

<a id="ep-post-webpages-goform-vpn"></a>
#### `POST (_method=PUT) /webpages/goform/Vpn`
**Kind:** write · **Read-safe:** no (write) · **Live:** — · **Pages:** [security_vpn](fizz-cusadmin-pages-and-help.md#page-security_vpn) (hidden (intended Security > VPN))

- **Purpose** (security_vpn): Save the VPN client config
- **Request format** (security_vpn): model=<JSON of the whole fetched model with edits, plus "vpn":"1">&csrf=<token>. This is 'create' if the GET object has no 'id'; otherwise _method=PUT is added.

**Request model fields**

| Field | Type | Values / format | Meaning |
|---|---|---|---|
| `vpn` | string | "1" | Apply marker |
| `vpnconnecttype` | string | 1\|2 | 1 = L2TP/IPSec, 2 = PPTP ('0' is changed to '2') |
| `ipsec,prekey,vpnL2tpAddrtype,l2tpaddr,l2tpdomain,vpnpptpAddrtype,pptpaddr,pptpdomain,vpnusername,vpnpassword,lanif,interface` | string |  | See uiFields. Text inputs update the model on blur. |

- **Notes** (security_vpn): Success and failure use the misspelled tags 'info_Save_Success' and 'info_Save_Failed', which are missing from the dict, so 'Undefined' is shown.
- **Source:** js/security_vpn.js:122-205 (vpnClientInfoList.models[0].save('vpn','1'))

<a id="open-questions"></a>
## 6. Open questions (from code analysis; items answered live are in §2)

- (common-status-cm) lib/backbone.js is not in the download. The rule that a collection with listName reads resp[listName] is inferred, not verified: mainApp.js:477 reads data.Users_list from /1/Device/Users/Manage, admin_management.js declares listName 'Users_list', and status_wireless.js:140 reads data.Hosts_List. The exact Backbone version (0.9.9/0.9.10-style reset-on-fetch) is also inferred.
- (common-status-cm) Radios listName is spelled 'Raidos_List' (status_wireless.js:4,27). Unverified whether the server's JSON key has the same misspelling.
- (common-status-cm) Spectrum: the data endpoints for the Scan / RealTime Monitor / Constellation tabs are in js/spectrum_app/** (controller 'Spectrum'; views scancharts, rtcharts, conspanel), which was not downloaded.
- (common-status-cm) Speed test: advanced_speedtest.html loads js/KPIGauge/KPIGauge.js (not downloaded), not js/advanced_speedtest.js. advanced_speedtest.js uses missing templates (#speedtest-template, #speedResult-template), so POST /goform/SpeedTest and GET /data/getSpeedTestResult.asp may be dead code. The live endpoints may be in KPIGauge.js.
- (common-status-cm) Keyword filter endpoints /1/Device/Firewall/KeywordFilter/Rules, /1/Device/Firewall/KeywordFilter/Status and /1/Device/Firewall/KeywordFilter/TrustRules appear only in commented-out code (status_overview.js:209-282). No keyword-filter page exists in the download.
- (common-status-cm) /1/Device/WiFi/Radios/Survey is referenced by status_wireless.js but has no trigger in status_wireless.html. Its live users are admin_diag.js and wireless_advanced.js (POST to /1/Device/WiFi/Radios/Survey[/1|/2]). Whether a GET starts a radio scan is unknown.
- (common-status-cm) index.html defines #battery-template (battCharge, battRemain, battPsm) but nothing renders it. The endpoint that would supply those fields is unknown; the shell only uses /1/Device/Menu/Battery and /1/Device/Menu/BatteryCharging.
- (common-status-cm) Guest portal and URL-block pages use relative paths (../app/controllers/guest_terms.php, data/system_model.asp, data/user_type.asp). The absolute paths depend on where those pages are served; wireless_basic.js uses guest/app/controllers/guest_terms.php?id=Image.
- (common-status-cm) Unknown whether menu items (/1/Device/Menu/Main and /Sub), downstream rows (/1/Device/CM/DsInfo) and /data/getDocsis.asp objects carry an 'id' attribute. This decides whether their saves add _method=PUT and X-HTTP-Method-Override, or are plain create POSTs.
- (common-status-cm) The possible login failure values of {result} are not listed in the JS. They are used as dict keys; likely candidates are Error_Username_Wrong, Error_Password_Wrong, Error_Username_And_Password_Null and Error_Length_Password_Username. Any lockout or too-many-attempts code is unknown.
- (common-status-cm) The session cookie name and attributes are not visible in the static files. It is also unknown whether the server rejects Backbone writes with a missing or stale csrf, and whether each GET /1/Device/Users/CSRF rotates the token.
- (common-status-cm) Unknown whether GET /1/Device/Users/Alive refreshes the server-side idle timer. The client deliberately excludes it from its own idle reset.
- (common-status-cm) The format of wanIP (Router/SysInfo) and ip (CM/SysInfo) is unclear: JSON array or a string holding a JS array literal. The client eval()s both.
- (common-status-cm) Unknown whether the server still serves the APIs of menu items marked visible:false on Fizz (CM/DsInfo, MoCA, /goform/Basic, Router/TR069, etc.), or only hides them in the menu.
- (common-status-cm) advanced_speedtest.html's 'Auto' / 'Self-assigned' server buttons have no JS handler in the downloaded code, and the Ookla Server Address row is hidden. How speedtestIsts is set is unknown.
- (common-status-cm) Referenced only in comments elsewhere (other groups): goform/Restore (admin_backup.html:22) and goform/Reboot / goform/Wireless urlRoot comments. lib/dict_chita.js (Chita models only) is not downloaded.
- (basic-advanced) lib/backbone.js was not in the download. The pages strongly suggest that Collection.parse is customized to unwrap response[listName]: status_wireless.js and wireless_advanced.js read data.Hosts_List from a raw GET /1/Device/Hosts, and the code reads multiple models from RIPs_List and StaticRouter_List. Under that reading, GETs for collections with a listName return {"<listName>":[...]}. For writes made with collection.sync('update') (DHCP reservations, switch ports, static routes, RIP), standard Backbone sends model=<bare JSON array>. Whether the customized build wraps that array in {listName:[...]} needs checking against a real request capture.
- (basic-advanced) Single-object GETs whose save does not first set an id: /1/Device/DHCP/Lan (saved to /1/Device/DHCP/1) and /1/Device/Router/PortForward|PortTrigger/Status (master toggle). If those objects include an 'id', Backbone adds form _method=PUT and X-HTTP-Method-Override; if not, it sends a plain POST. The PF/PT master toggle always carries "_method":"PUT" inside the model JSON either way.
- (basic-advanced) Static Route Remove calls model.destroy() without unsetting id. If StaticRouter_List items carry an 'id', clicking Remove immediately sends POST /1/Device/Routing/staticRouter with _method=DELETE for that single route, before Save. Not determinable statically.
- (basic-advanced) Meaning of /1/Device/Users/Type 'Type': basic_capability maps '1' to showMSO=true, and basic_moca shows the full control set for '1' and a reduced set for '2'. Which value the Fizz 'cusadmin' account gets is unknown.
- (basic-advanced) Port Forwarding rule 'origin': '2' makes Manage and Remove read-only in the UI. Probably UPnP- or ACS-created rules (inference). New rules are sent with origin '1'.
- (basic-advanced) Port Triggering new-rule default protocol is 'Both' (mixed case), which matches no select option ('BOTH'). If the user never touches the select, 'Both' is sent; it is unknown whether the backend accepts it.
- (basic-advanced) DDNS save check uses provider '14' for token mode, but DuckDNS is '13' in the select. With DuckDNS the client still requires username and password. The backend's expected fields for provider 13 are presumably ddnsToken and ddnsHostnames.
- (basic-advanced) DHCP reservation hostName is written with JS escape() (%uXXXX for non-ASCII) but read with decodeURIComponent. Server-side storage and decoding of non-ASCII names is unknown.
- (basic-advanced) advanced_rip (hidden on Fizz) probably fails on first render (it renders models[-1] before the success callback sets the interface). The endpoint shapes above come from the code, not from a working page.
- (basic-advanced) Response bodies of the POST writes are not parsed by most pages (any 2xx JSON is treated as success). Only Port Forwarding add/edit checks errCode=='000', errMsg ('Invalid Paramters.-5' = local IP not in LAN pool) and ids{<protocol>:id}. Other errCode/errMsg values for these endpoints cannot be determined statically.
- (wireless-mta) Hitron's customized lib/backbone.js was not downloaded. Collections declare listName (e.g. 'Raidos_List' [sic], 'SSIDs_List', 'Rules_List', 'Hosts_List', 'Advanced_List', 'APs_List', 'Client_List', 'atfList', 'ssidList', 'DHCP_List', 'SF_List', 'CallLog_List'). I assumed the custom parse unwraps resp[listName], so those GET responses look like {"<listName>":[...]}. Two $.getJSON calls that read data.Hosts_List directly support this. Collections without listName (WPS, GuestSSID, AccessControl/Status, DHCP/Lan, MTA StatusInfo/DhcpInfo, mta_diagnostics.asp) appear to return a single object, read as models[0].
- (wireless-mta) Backbone version is assumed to be 0.9.x: the code relies on the fetch 'reset' event, and destroy() on a new model sends no request. Under that assumption, removing an Access Control entry sends no DELETE. In the /1/Device/WiFi/Save batch, Radio and Guest objects are added to the same collection as SSID objects. If they carry an 'id' that equals the id of a changed SSID, Backbone would quietly drop them from the batch. Whether Radios/GuestSSID objects have an id is unknown.
- (wireless-mta) Which controls show on the Fizz unit depends on runtime values I can't see statically: wifiChip, ssidRepeat and DeploymentName from /1/Device/CM/Version; showMSO and hybridWebEnable from Radios/Advanced; portalmode from GuestSSID; RegulatoryDomain and supportedMode from Radios. One capture of each GET would settle them.
- (wireless-mta) Meaning of SSIDs.securityMode: the code treats '21' as WPA3 and blocks WPS, but the full enum is not in the code. MTA voiceProtocol values '1' and '2' are also not documented (likely SIP vs NCS/MGCP).
- (wireless-mta) Is a plain GET of /1/Device/WiFi/Radios/Survey/{1|2} free of side effects? The UI starts the scan with a POST (_method=PUT) and then only polls with GET, so I marked the GET readSafe, but I did not confirm the server behaviour.
- (wireless-mta) Relative URLs resolve against the page location. If the UI is at /webpages/index.html, then 'guest/app/controllers/guest_terms.php?id=Image' becomes /webpages/guest/app/controllers/guest_terms.php?id=Image, and 'data/getWmminfo.asp?radio=N' becomes /webpages/data/getWmminfo.asp. guest_login.html instead uses '../app/controllers/guest_terms.php'. Which absolute path is real is unknown. The legacy /data/*.asp endpoints (getWmminfo.asp, mta_diagnostics.asp) may not exist on 7.3.5.1.2b21.
- (wireless-mta) Several requests go out without the csrf token: /1/Device/WiFi/GuestSSID/BackImage (form POST), /1/Device/WiFi/TermsUpload (multipart via iframe) and the $.getJSON of /1/Device/Hosts. It is unknown whether the server requires csrf on the two uploads. The TermsUpload form also carries an extra hidden field 'file'='[object HTMLInputElement]' before the real file part.
- (wireless-mta) Menu ids for the hash route '#<template>/m/<menuId>/s/<subMenuId>' come from /1/Device/Menu/Main and /1/Device/Menu/Sub and are not in the static files. dict.js also has 'Menu_Mta_EventLog' and EMTA_EventLog_* strings, but no mta_eventlog.html/js was downloaded. That page, with its likely event-log and clear endpoints, may exist and is not covered here.
- (wireless-mta) dict.js keys that are missing in English and therefore show 'Undefined': Mta_LineDiagnostics_Start (Diagnostics Start button) and Wireless_Advanced_Band_Steering_Alert_Off (a post-save alert that never fires, because it compares 'Enabled'/'Disabled' while the real values are ON/OFF). Wireless_Advanced_DFS_Block exists only in French (used on Chita models only).
- (admin-security) lib/backbone.js was not in the download, so the Hitron-modified Collection.parse and fetch semantics for the 'listName' property cannot be verified. The responses are probably either bare JSON arrays or objects that wrap the array under listName (e.g. {"Rules_List":[...]}, {"APs_List":[...]}, {"Log_List":[...]}). Collections without listName (Firewall/Level, Time, IpPass, USB, Firewall/VPN, Inbound/Status, ServiceFilter/Status, DeviceFilter/Type, Diagnostics/*) are read as element [0] of an array. The exact top-level shape needs one live GET to confirm.
- (admin-security) Do list items returned by the rule endpoints (Inbound/Rules, ServiceFilter/Rules and TrustRules, DeviceFilter/Rules, /data/getRemoteList.asp) carry an 'id' attribute? If so, the Remove buttons' model.destroy() would make Backbone sync a DELETE. For collections without postUrl or urlRoot, hitronSync would throw urlError and the removal would break. For admin_remote it would POST /goform/RemoteListCollection with _method=DELETE.
- (admin-security) Backup Upload sends no csrf field. The hidden 'file' text part's value is String(window.file) and almost certainly the literal '[object HTMLInputElement]'. Does the server require or ignore either?
- (admin-security) The Restore -> Reboot chain reuses one Backbone model. Any attributes in the /1/Device/Router/Backup/Restore response (e.g. errCode/errMsg, or an id) get merged into the model and resent to /1/Device/CM/Reboot alongside filename and restoreReset. An id would also turn that request into _method=PUT.
- (admin-security) /1/Device/CM/Reboot multiplexes reboot ({"reboot":"1"}), factory reset ({"factoryReset":"1"}) and post-restore reboot ({"restoreReset":"1"}). The response body is never inspected, so its shape (probably {errCode, errMsg}) is unknown.
- (admin-security) Hidden pages admin_remote (/data/getAdminAc.asp, /data/getRemoteAllowAllStatus.asp, /data/getRemoteList.asp, /goform/RemoteListCollection) and security_vpn (relative data/vpn.asp and goform/Vpn under /webpages/) use legacy non-REST endpoints that probably do not exist on firmware 7.3.5.1.2b21.
- (admin-security) security_firewall saves only fwInfoList.models[0]. If GET /1/Device/Firewall/Level returns both IPv4 and IPv6 entries, does the server accept an array or a mode-specific save? The UI never sends the second entry.
- (admin-security) /1/Device/Users/Manage: the server must undo JS escape() on NewUsername and the password fields. Which errMsg tags it actually returns is inferred from unused dict keys (Error_Old_Password_Wrong, Error_Username_Repeated, Error_Username_Reserved, Error_Admin_Management_Change_Username_1/2, ...), and the GET may contain more fields than adminUsername, idleTime and usertype.
- (admin-security) Whether a plain GET of /1/Device/WiFi/Radios/Survey or /1/Device/Diagnostics/{Ping|TraceRoute|Speedtest} is purely a result read (assumed readSafe=true) or could start or refresh a scan or test was not verified.
- (admin-security) Keyword Filter: only GET URLs appear, all in commented-out code. The write endpoint and whether the Status/Rules/TrustRules GETs are still implemented on this firmware are unknown.
- (admin-security) Tags referenced but missing from the English dict, which therefore show 'Undefined': Info_File_Upload_Fail (admin_backup), info_Save_Success and info_Save_Failed (security_vpn), and the langTag ids diagTitle and diagHelp (admin_diag, overwritten at runtime). The dict defines Admin_Usb_Help_Body twice, but the first copy is commented out, so the live one is used.
