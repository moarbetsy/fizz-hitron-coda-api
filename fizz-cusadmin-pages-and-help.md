# Fizz CODA-4680-FIZ — every page: fields, Help text, endpoints

Firmware 7.3.5.1.2b21. Extracted 2026-12-04/05 from the page templates/scripts the modem serves. The Help dialog text is Hitron’s and is not copied here: print any page’s Help from your own modem with `python fizz_modem_client.py help <page>` (add `--lang fr` for French). Pages marked **hidden** exist in the firmware but Fizz hides them from the menu; their APIs still answer (see [API reference §2](fizz-modem-api.md#verified-live-facts)).

| Page | Menu path | On Fizz menu | Help | Endpoints |
|---|---|---|---|---|
| [session](#page-session) | n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js) | yes | — | 15 |
| [status_overview](#page-status_overview) | Status > Overview | yes | — | 7 |
| [status_system](#page-status_system) | Status > System Information | yes | — | 1 |
| [status_wireless](#page-status_wireless) | Status > Wireless | yes | — | 6 |
| [basic_lan](#page-basic_lan) | Basic > LAN Setup | yes | yes | 6 |
| [basic_capability](#page-basic_capability) | Basic > Gateway Function | yes | yes | 3 |
| [basic_pf](#page-basic_pf) | Basic > Port Forwarding | yes | yes | 8 |
| [basic_pt](#page-basic_pt) | Basic > Port Triggering | yes | yes | 8 |
| [basic_dmz](#page-basic_dmz) | Basic > DMZ | yes | yes | 3 |
| [basic_landns](#page-basic_landns) | Basic > DNS | yes | yes | 3 |
| [wireless_basic](#page-wireless_basic) | Wireless > Basic Settings | yes | yes | 10 |
| [wireless_access](#page-wireless_access) | Wireless > Access Control | yes | yes | 4 |
| [wireless_advanced](#page-wireless_advanced) | Wireless > Advanced | yes | yes | 8 |
| [admin_management](#page-admin_management) | Admin > Management | yes | yes | 2 |
| [admin_diag](#page-admin_diag) | Admin > Diagnostics | yes | yes | 9 |
| [admin_backup](#page-admin_backup) | Admin > Backup | yes | yes | 5 |
| [admin_timesetting](#page-admin_timesetting) | Admin > Time Setting | yes | yes | 2 |
| [admin_usb](#page-admin_usb) | Admin > USB Storage | yes | yes | 4 |
| [admin_devreboot](#page-admin_devreboot) | Admin > Device Reset | yes | yes | 2 |
| [admin_ippass](#page-admin_ippass) | Admin > IP Passthrough | yes | yes | 2 |
| [security_firewall](#page-security_firewall) | Security > Firewall | yes | yes | 2 |
| [security_inbound](#page-security_inbound) | Security > IPv6 Inbound | yes | yes | 3 |
| [security_servicefilter](#page-security_servicefilter) | Security > Port Blocking | yes | yes | 4 |
| [security_macfilter](#page-security_macfilter) | Security > Device Filter | yes | yes | 4 |
| [security_vpnpt](#page-security_vpnpt) | Security > VPN Passthrough | yes | — | 2 |
| [advanced_switch](#page-advanced_switch) | Advanced > Switch Setup | yes | yes | 2 |
| [basic_ddns](#page-basic_ddns) | Advanced > DDNS | yes | yes | 3 |
| [advanced_route](#page-advanced_route) | Advanced > Static Route | yes | yes | 3 |
| [advanced_location](#page-advanced_location) | Advanced > Device Location | yes | yes | 2 |
| [status_docsis_wan](#page-status_docsis_wan) | Status > DOCSIS WAN (hidden on Fizz) | hidden | — | 6 |
| [status_moca](#page-status_moca) | Status > MoCA (hidden on Fizz) | hidden | — | 2 |
| [advanced_docsis](#page-advanced_docsis) | Advanced > Docsis (hidden on Fizz) | hidden | yes | 2 |
| [advanced_spectrum](#page-advanced_spectrum) | Advanced > Spectrum (hidden on Fizz) | hidden | — | 1 |
| [advanced_speedtest](#page-advanced_speedtest) | Advanced > Speed Test (hidden on Fizz) | hidden | yes | 3 |
| [advanced_tr069](#page-advanced_tr069) | Advanced > TR-069 (hidden on Fizz) | hidden | yes | 2 |
| [guest_login](#page-guest_login) | hidden - standalone captive-portal page for the Guest Wi-Fi SSID (guest_login.html) | hidden | — | 3 |
| [url_block](#page-url_block) | hidden - standalone blocked-URL page (url_block.html), shown when parental control blocks a site | hidden | — | 2 |
| [spectrum](#page-spectrum) | hidden - iframe document used by Advanced > Spectrum (spectrum.html) | hidden | — | 2 |
| [basic_dns](#page-basic_dns) | hidden (alternate template for Basic > DNS) | hidden | yes | 2 |
| [basic_moca](#page-basic_moca) | hidden (Basic > MoCA) | hidden | yes | 3 |
| [basic_wan](#page-basic_wan) | hidden (Basic > WAN Setup) | hidden | yes | 3 |
| [advanced_rip](#page-advanced_rip) | hidden (Advanced > RIP Control) | hidden | yes | 2 |
| [wireless_atf](#page-wireless_atf) | hidden (intended: Wireless > ATF) | hidden | yes | 3 |
| [wireless_ipsetting](#page-wireless_ipsetting) | hidden (intended: Wireless > IP Setting) | hidden | yes | 3 |
| [mta_linestatus](#page-mta_linestatus) | hidden (intended: MTA > Status) | hidden | — | 1 |
| [mta_dhcp](#page-mta_dhcp) | hidden (intended: MTA > DHCP) | hidden | — | 1 |
| [mta_serviceflow](#page-mta_serviceflow) | hidden (intended: MTA > Service Flow) | hidden | — | 2 |
| [mta_calllog](#page-mta_calllog) | hidden (intended: MTA > Call Log) | hidden | — | 1 |
| [mta_diagnostics](#page-mta_diagnostics) | hidden (intended: MTA > Diagnostics) | hidden | — | 1 |
| [admin_remote](#page-admin_remote) | hidden (intended Admin > Remote Management) | hidden | yes | 4 |
| [admin_log](#page-admin_log) | hidden (intended Admin > Access Logs) | hidden | — | 2 |
| [security_vpn](#page-security_vpn) | hidden (intended Security > VPN) | hidden | yes | 2 |
| [security_log](#page-security_log) | hidden (intended Security > Logs) | hidden | — | 2 |
| [security_keyword](#page-security_keyword) | hidden (no template on this firmware; dict label Menu_Security_Kwd = 'Security > Keyword Filter') | hidden | yes | 3 |

<a id="page-session"></a>
## n/a - login.html + index.html shell (js/mainApp.js, lib/hitronSync.js, lib/jquery.hitronext.js) — `session`

**Title:** Login page and main application shell  
**Description:** login.html: model name + 'Login' title, Username, Password, Language selector (English / Français, stored only in the LANG_COOKIE cookie), 'Remember me on this computer' (stores the credentials in cookies userName/password), Login button. Error box: 'Login Failed' + message. The footer shows app-store badges and QR codes from CM/Version: if MeshEnable=='0' and (DeploymentName=='RETAIL' or HitronCloudStatus) it shows the MyHitron+ guidance 'To manage your network from anywhere, download the MyHitron+ app.' with iOS/Android QR codes from QRCodeURLIOS/QRCodeURLAndroid. If MeshEnable!='0' and not ROGERS it shows 'To unlock full feature, please scan the QR code….' with default URL https://smarthome.plume.com/us/app. Also a copyright line. Videotron/Fizz deployments get Videotron CSS/logo. index.html: top nav (main menus), language dropdown, user dropdown (name from Users/Name, Logout), battery indicator, header Title/Subtitle with a QR block when MeshEnable=='1', a submenu pill bar and #maincontent. There is no first-run wizard or EasyConnect logic in these files. No Help modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Username | text #user_login (maxlength 127) |  | `model.username` | Required; escape()-encoded in the JSON |
| Password | password #user_password (maxlength 63) |  | `model.password` | Required; Enter key submits |
| Language | select #selLanguage | en_US English; fr_CA Français |  | Cookie LANG_COOKIE + reload; no API call |
| Remember me on this computer | checkbox #user_remember_me |  |  | Stores cookies userName and password in plaintext for 30 days |
| Login | button #btnLogin |  |  |  |
| Logout | menu link #btnLogout |  |  | POST /1/Device/Users/Logout |
| Current user | text #currentUser |  |  | From /1/Device/Users/Name, truncated to 8 characters plus '...' |
| Battery | icon + percentage |  |  | Shown if BatteryMenuList != '101' |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/CM/Version`](fizz-modem-api.md#ep-get-1-device-cm-version) — Model/deployment info; also works before login
- [`POST /1/Device/Users/Login`](fizz-modem-api.md#ep-post-1-device-users-login) — Authenticate and create the session cookie
- [`GET /1/Device/Users/CSRF`](fizz-modem-api.md#ep-get-1-device-users-csrf) — Get the CSRF token for Backbone writes
- [`GET /1/Device/Users/Name`](fizz-modem-api.md#ep-get-1-device-users-name) — Logged-in user name for the nav bar
- [`GET /1/Device/Menu/Battery`](fizz-modem-api.md#ep-get-1-device-menu-battery) — Battery charge level
- [`GET /1/Device/Menu/BatteryCharging`](fizz-modem-api.md#ep-get-1-device-menu-batterycharging) — Battery charging state
- [`GET /1/Device/Menu/Main`](fizz-modem-api.md#ep-get-1-device-menu-main) — Top-level menu list (including visibility and the selected item)
- [`POST /1/Device/Menu/Main`](fizz-modem-api.md#ep-post-1-device-menu-main) — Tell the server which main menu (and submenu) is now selected; changes what /1/Device/Menu/Sub returns
- [`GET /1/Device/Menu/Sub`](fizz-modem-api.md#ep-get-1-device-menu-sub) — Submenus of the currently selected main menu
- [`POST /1/Device/Menu/Sub`](fizz-modem-api.md#ep-post-1-device-menu-sub) — Tell the server which submenu/page is now selected
- [`GET /1/Device/Users/Manage`](fizz-modem-api.md#ep-get-1-device-users-manage) — Read the user list; the shell only uses idleTime for the client idle timer
- [`GET /1/Device/Users/Alive`](fizz-modem-api.md#ep-get-1-device-users-alive) — Connectivity/keep-alive probe
- [`POST /1/Device/Users/Logout`](fizz-modem-api.md#ep-post-1-device-users-logout) — End the session
- [`GET /1/Device/Users/Type`](fizz-modem-api.md#ep-get-1-device-users-type) — Is the current user the MSO (ISP) account?

<a id="page-status_overview"></a>
## Status > Overview — `status_overview`

**Title:** Overview - 'This menu displays important information of the device' (main-menu header: 'Status' / 'This menu shows the status of the device')  
**Description:** Read-only dashboard with four sections: System Overview; Wireless Overview (only the primary 2.4G and 5G SSIDs, i.e. SSID id 1 and 2); Service Filter (port-blocking on/off, its rules, and the trusted-PC list); Device Filter (block type and rules). A Keyword Filter section exists only as commented-out HTML/JS. When routerMode=='Bridge' the wireless, service-filter and device-filter tables are hidden. The page has no Save or Help button and does not poll: everything is fetched once when the page loads.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Model | text |  | `Model` | e.g. 'CODA-4680-FIZ (2A)' |
| Model Name | text |  | `ModelReport` | Shown only when global modelName (from /1/Device/CM/Version) starts with 'CODA-4' |
| Software Version | text |  | `SoftwareVersion` |  |
| Gateway Serial Number | text |  | `SerialNum` |  |
| System Time | text |  | `sysTime` | 'YYYY-MM-DD HH:MM:SS' |
| LAN Up Time | text |  | `systemLanUptime` | Seconds, formatted client-side as 'DDD day HHh:MMm:SSs' ('days' when DDD != 000) |
| WAN Up Time | text |  | `systemWanUptime` | Same formatting |
| WAN IP Address | text |  | `wanIP` | Array [IPv4, IPv6], shown as 'v4,v6', v4 only, or v6 only. If both are empty, WAN IP and WAN DNS are blanked. An orange 'Ether WAN Mode' label is added when lanAsWanMode==1. |
| WAN DNS | text |  | `dns, secDNS` | Shown as '<dns> /<secDNS>'; the secDNS part is omitted when secDNS=='none' |
| Additional Provisioning | text | '0' In Progress, '1' Completed, '2' Disabled | `SecondaryRgStatus` | Row shown only if SecondaryRgStatus < 3 (not shown on Fizz) |
| Wireless Overview: SSID name + 'in service'/'Down' | badge |  | `ssidName, enable, wlsEnable` | ssidName is unescape()d. 'in service' when enable=='ON' && wlsEnable=='ON', otherwise 'Down'. |
| Broadcast SSID | text | ON -> Enabled, else Disabled | `visible` |  |
| Security Mode | text | 0 Open; 1 WEP-64bit; 2 WEP-128bit; 3 WPA-TKIP; 4 WPA-AES; 5 WPA2-TKIP; 6 WPA2-AES; 7 WPA-TKIP; 8 WPA-AES; 9 WPA2-TKIP; 10 WPA2-AES; 11 WPA-TKIP/AES (WPA-AES if hiddenWepAtkip=='Hidden'); 12 WPA2-TKIP/AES (WPA2-AES if Hidden); 13 WPA/WPA2-TKIP; 14 WPA/WPA2-AES; 15 WPA/WPA2-TKIP/AES (WPA/WPA2-AES if Hidden); 16 WPA-TKIP/AES; 17 WPA2-TKIP/AES; 18 WPA/WPA2-TKIP; 19 WPA/WPA2-AES; 20 WPA/WPA2-TKIP/AES; 21 WPA3-AES; 22 WPA2/WPA3-AES | `securityMode, SecuMode, hiddenWepAtkip` | Prefixed 'EAP-' when SecuMode==3 |
| Key1..Key4 | text |  | `wepKey1..wepKey4, txKey` | WEP rows only when authMode<=1 && encryptType!=0. An 'Active' badge marks the key matching txKey ('1'-'4'). |
| Security Key | text |  | `passPhrase, passMsoHidden` | unescape(passPhrase) is HTML-encoded for display, or '********' if passMsoHidden=='1'. Hidden when authMode<=1 or SecuMode==3. |
| Service Filter (status) | badge | ON -> Active, else Inactive | `allRulesOnOff` |  |
| Service Filter rows: Host Name / Protocol / Port Range / Managed Time / Managed Weekdays | table | protocol 1 TCP, 2 UDP, 3 TCP/UDP; blockedWeekdays is a 7-char string of '0'/'1', index 0 = Sunday ... 6 = Saturday ('1' = red/blocked) | `appName, protocol, port_start, port_end, tacStartHour, tacStartMin, tacEndHour, tacEndMin, blockedWeekdays` | Time is rendered as 'From HH:MM To HH:MM' |
| Trusted PC List: Device Name / IP Address / Status | table | btnStatus 'Enabled' -> Enabled, else Disabled | `hostname, trustIp, btnStatus` |  |
| Device Filter (block type) | badge | 'Allow All', 'Allow Listed', anything else -> 'Block Listed' | `blockType` |  |
| Device Filter rows: Host Name / MAC Address / Managed Time / Managed Weekdays | table |  | `hostName, macAddr, tacStartHour, tacStartMin, tacEndHour, tacEndMin, blockedWeekdays` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/Router/SysInfo`](fizz-modem-api.md#ep-get-1-device-router-sysinfo) — System overview (shared with Status > System Information)
- [`GET /1/Device/WiFi/SSIDs`](fizz-modem-api.md#ep-get-1-device-wifi-ssids) — SSID list; overview shows the entries with id==1 (primary 2.4G) and id==2 (primary 5G)
- [`GET /1/Device/Firewall/ServiceFilter/Status`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-status) — Global on/off state of Service Filter (Port Blocking)
- [`GET /1/Device/Firewall/ServiceFilter/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-rules) — Service-filter (port-blocking) rules
- [`GET /1/Device/Firewall/ServiceFilter/TrustRules`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-trustrules) — Service-filter trusted PCs
- [`GET /1/Device/Firewall/DeviceFilter/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-devicefilter-rules) — Device (MAC) filter rules
- [`GET /1/Device/Firewall/DeviceFilter/Type`](fizz-modem-api.md#ep-get-1-device-firewall-devicefilter-type) — Device-filter mode

<a id="page-status_system"></a>
## Status > System Information — `status_system`

**Title:** System Information - 'This menu displays general information of the device'  
**Description:** Read-only system information in two tables: device/time on the left, WAN/LAN addressing and traffic counters on the right. Footnote: '* Traffic Counter is counting since the last system bootup.' In Bridge mode the right-hand table and the LAN Up Time row are hidden. No Help button and no polling.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Model | text |  | `Model` |  |
| Software Version | text |  | `SoftwareVersion` |  |
| Gateway Serial Number | text |  | `SerialNum` |  |
| HFC MAC Address | text |  | `rfMac` |  |
| System Time | text |  | `sysTime` |  |
| Time Zone | text | 0_1_0 UTC-12:00 International Date Line West, Kwajalein; 1_1_0 UTC-11:00 Midway Island, Samoa; 2_1_0 UTC-10:00 Hawaii; 2_2_1 UTC-10:00 Aleutian; 3_1_1 UTC-09:00 Alaska; 4_1_1 UTC-08:00 Pacific Time(US & Canada); 5_1_0 UTC-07:00 Arizona; 5_2_1 UTC-07:00 Mountain Time(US & Canada); 6_1_1 UTC-06:00 Mexico; 6_2_1 UTC-06:00 Central Time(US & Canada); 7_1_0 UTC-05:00 Colombia, Eastern Time, Indiana(East); 7_2_1 UTC-05:00 Eastern Time(US & Canada); 8_1_0 UTC-04:00 Bolivia, Venezuela; 8_2_1 UTC-04:00 Atlantic Time(Canada), Brazil West; 9_1_1 UTC-03:30 Newfoundland; 10_1_1 UTC-03:00 Brazil East, Greenland; 11_1_1 UTC-02:00 Mid-Atlantic; 12_1_1 UTC-01:00 Azores; 13_1_0 UTC+00:00 Gambia, Liberia, Morocco; 13_2_1 UTC+00:00 Greenwich Mean Time: Dublin, London, Lisbon; 14_1_0 UTC+01:00 Tunisia; 14_2_1 UTC+01:00 France, Germany, Italy; 15_1_0 UTC+02:00 South Africa; 16_1_0 UTC+03:00 Iraq, Jordan, Kuwait; 17_1_0 UTC+04:00 Armenia; 18_1_0 UTC+05:00 Pakistan, Russia; 19_1_0 UTC+05:30 Bombay, Kalkutta, Madras; 20_1_0 UTC+06:00 Bangladesh, Russia; 21_1_0 UTC+07:00 Thailand, Russia; 22_1_0 UTC+08:00 Shanghai, Hong Kong, Australia Western; 22_2_0 UTC+08:00 Taipei, Singapore; 23_1_0 UTC+09:00 Japan, Korea, South Australia; 24_1_0 UTC+10:00 Guam, Russia; 24_2_1 UTC+10:00 Sydney; 25_1_0 UTC+11:00 Solomon Islands; 26_1_1 UTC+12:00 Auckland, Fiji, Kamchatka | `tz` | Row hidden when tz=='--'. Fizz shows '7_2_1' (Eastern). |
| LAN Up Time | text |  | `systemLanUptime` | Seconds -> 'DDD day HHh:MMm:SSs'; hidden in Bridge mode |
| WAN IP Address | text |  | `wanIP` | eval()'d [v4, v6]: v6 only if v4=='' ; v4 only if v6 is '' or ' '; otherwise 'v4,v6' |
| WAN Receiving | text |  | `wanRx` | Preformatted, e.g. '2.63G Bytes' |
| WAN Sending | text |  | `wanTx` |  |
| Private LAN IP Address | text |  | `privLanIP` | e.g. '192.168.0.1/24' |
| LAN Receiving | text |  | `lanRx` |  |
| LAN Sending | text |  | `lanTx` |  |
| WAN Up Time | text |  | `systemWanUptime` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/Router/SysInfo`](fizz-modem-api.md#ep-get-1-device-router-sysinfo) — System information

<a id="page-status_wireless"></a>
## Status > Wireless — `status_wireless`

**Title:** Wireless Status - 'This menu displays the current wireless status'  
**Description:** Read-only Wi-Fi status: per radio (2.4 GHz, then 5 GHz) on/off, mode and channel; SSID overview for every SSID (2.4G first, then 5G), each with broadcast, WMM, security mode and key; Guest SSID overview; and a 'Wireless Clients' button that opens a modal listing associated stations. JS for a site-survey modal is present but its UI (#wlsSurvey, #btnRefresh, #SurveyModal, #surveylist) is not in this HTML, so that code is dead here. No Help button.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Wireless Status (2.4 GHz / 5 GHz) | text | ON\|OFF | `wlsOnOff (per radio, keyed by band)` |  |
| Wireless Mode (2.4 GHz / 5 GHz) | text | 0 '802.11 b Only' (only if supportedMode contains 'b'); 1 g Only; 2 n Only; 3 b/g/n Mixed (needs 'b'); 4 g/n Mixed; 5 b/g Mixed (needs 'b'); 6 ac Only; 7 a Only; 8 a/n Mixed; 9 a/n/ac Mixed; 10 b/g/n/ax Mixed (or g/n/ax Mixed without 'b'); 11 a/n/ac/ax Mixed; else 'Unknown Mode' | `wlsMode, supportedMode` | Shown only when wlsOnOff=='ON'. Fizz shows 3 on 2.4G and 9 on 5G. |
| Wireless Channel (2.4 GHz / 5 GHz) | text |  | `wlsChannel, wlsCurrentChannel` | wlsChannel==0 -> 'Auto(<wlsCurrentChannel>)' |
| SSID Overview: SSID + 'in service'/'Down' | badge |  | `ssidName, wlsEnable, enable` | ssidName is decodeURIComponent()'d then HTML-entity-encoded. 'in service' when wlsEnable=='ON' && enable=='ON'. |
| Broadcast SSID | text | ON -> Enabled / Disabled | `visible` |  |
| WMM(QOS) | text | ON -> Enabled / Disabled | `wmm` |  |
| Security Mode | text | SecuMode 0 -> Open; authMode/encryptType: 2/2 WPA-TKIP, 2/3 WPA-AES, 2/4 WPA-TKIP/AES, 3/2 WPA2-TKIP, 3/3 WPA2-AES, 3/4 WPA2-TKIP/AES, 4/2 WPA/WPA2-TKIP, 4/3 WPA/WPA2-AES, 4/4 WPA/WPA2-TKIP/AES, 9/3 WPA3-AES, 10/3 WPA2/WPA3-AES | `SecuMode, authMode, encryptType` |  |
| Key1..Key4 (WEP) | text |  | `wepKey1..4, txKey` | Only when authMode<=1 && encryptType!=0 && id!=3 |
| Security Key | text |  | `passPhrase, passMsoHidden` | unescape(passPhrase) HTML-encoded; '********' if passMsoHidden=='1'; hidden when authMode<=1 |
| Guest Wireless Status | text | ON\|OFF | `enable (GuestSSID)` |  |
| Guest Wireless SSID | text |  | `ssidName (GuestSSID)` | decodeURIComponent() |
| Guest Wireless SSID (5 GHz) | text |  | `ssidName5G` |  |
| Guest Network Password | text |  | `pswd, passMsoHidden` | unescape()'d; masked if passMsoHidden=='1' |
| Wireless Clients (button #wlsStInfo) | button |  |  | Opens #ClientModal and fetches /1/Device/WiFi/Client. Disabled while loading, re-enabled 5 s after the result. |
| Wireless Clients modal: Host Name / MAC Address / AID / RSSI / DataRate / PhyMode / Channel ID / Bandwidth | table |  | `hostname (joined from /1/Device/Hosts by MAC), mac, aid, rssi (dBm), br, pm, ch, bw` | The DataRate column is removed on CODA-5xxx models |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/WiFi/Radios`](fizz-modem-api.md#ep-get-1-device-wifi-radios) — Per-radio status (fetched twice: by the basic-status view and by the 'advanced' view that renders the Wireless Clients button)
- [`GET /1/Device/WiFi/SSIDs`](fizz-modem-api.md#ep-get-1-device-wifi-ssids) — All SSIDs (sorted client-side 2.4G then 5G; the client overwrites the 'id' field with a running counter for display)
- [`GET /1/Device/WiFi/GuestSSID`](fizz-modem-api.md#ep-get-1-device-wifi-guestssid) — Guest SSID settings
- [`GET /1/Device/WiFi/Client`](fizz-modem-api.md#ep-get-1-device-wifi-client) — Associated wireless stations (on 'Wireless Clients' click)
- [`GET /1/Device/Hosts`](fizz-modem-api.md#ep-get-1-device-hosts) — LAN host table, used to map client MAC to host name
- [`GET /1/Device/WiFi/Radios/Survey`](fizz-modem-api.md#ep-get-1-device-wifi-radios-survey) — Wi-Fi site survey (neighbouring APs). Dead code on this page: no trigger element exists in status_wireless.html.

<a id="page-basic_lan"></a>
## Basic > LAN Setup — `basic_lan`

**Title:** Private LAN Setting (menu label: LAN Setup)  
**Description:** Sets the gateway's private LAN IP address and subnet mask, and controls the LAN DHCP server: on/off, lease time, and pool start and end. It also includes (a) a 'DHCP Reservation' modal (pick clients from the DHCP table or add them by hand, edit the reserved IP, remove entries, then Save, which posts the whole list), (b) a 'Connected Devices' table with paging (10 per page) and per-device Online/Pause buttons that post immediately, and (c) a 'Public LAN Setting' section (Public LAN IP and mask) that appears only when the GET returns showPublicLan=='true'. Cancel fetches the data again. Strings that are not a langTag id: when a LAN IP is a custom lease value the select gets the extra option '<n> seconds'. When the private LAN IP changes, the user must accept a confirm: 'Doing this will delete the DHCP Reservation table as…?'.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Private LAN IP Address | text input #priIpAddr (name privateLanIp) |  | `privateLanIp` | Required. $.hitron.checkIpInput: 4 decimal octets, first 1-223, middle 0-255, last 1-254, no leading zeros. On change, the first 3 octets of dhcpStarIp/dhcpEndIp are rewritten to match (adjustDhcp). Errors: 'IP address cannot be null.' / 'Invalid LAN IP address.' |
| Subnet Mask | text input #subIp (name subMask) |  | `subMask` | Required. checkMaskInput: contiguous mask, not 0.0.0.0. Errors: 'Subnet mask must be set.' / 'Invalid subnet mask value. Please use appropriate subnet mask.' |
| LAN DHCP Status | button group Enabled/Disabled | ON \| OFF | `dhcpOnOff` | Re-renders the form. If the Public LAN DHCP (dhcpPubOnOff) is also ON, the page shows 'Enabled Private LAN DHCP will automatically disable Public LAN DHCP' and sets dhcpPubOnOff=OFF. The template also checks the value 'Disabled', which disables the reservation button and the start/end inputs. |
| DHCP Reservation | button #btnDhcpReserv (opens #dhcpReserv modal) |  |  | Disabled when dhcpOnOff=='Disabled'. |
| DHCP Lease Time | select #leasetime | 1800=30 Minutes, 3600=1 Hour, 7200=2 Hours, 21600=6 Hours, 86400=1 Day, 172800=2 Days, 604800=1 Week, 1209600=2 Weeks, 315360000=Forever (seconds). Any other value from the GET is added as '<n> seconds'. | `leasetime` |  |
| DHCP Start IP | text input #startip |  | `dhcpStarIp` | Key is spelled 'dhcpStarIp' (no t). Same checkIpInput rules. |
| DHCP End IP | text input #endip |  | `dhcpEndIp` |  |
| Public LAN Setting > Public LAN IP Address | text input #pubIpAddr |  | `publicLanIp` | Shown only if showPublicLan=='true'. The heading uses langTag Basic_Setting_Public_LAN, which is missing from dict.js; the inline fallback text is 'Public LAN Setting'. |
| Public LAN Setting > Subnet Mask | text input #pubsubIp |  | `subPubMask` |  |
| (never rendered, inside if(0)) Public DHCP status / lease / start / end | buttons/select/inputs |  | `dhcpPubOnOff, publeasetime, dhcpPubStarIp, dhcpPubEndIp` | These keys still exist in the model and are echoed back on save. |
| Save Changes / Cancel / Help | buttons #btnApply / #btnCancel / link #myModal |  |  |  |
| Connected Devices: Show (becomes Refresh) | button #btnShowConnectedDevice |  |  | Fetches /1/Device/Hosts/1. Pager buttons << < > >> (#CDMTop/#CDMLast/#CDMNext/#CDMEnd) move the start index by 10 and appear only when hostNum>10. |
| Connected Devices table columns | table |  | `hostName, ip, macAddr, addressSource (Type), connectType (Interface), status (Status: '1'=Active, otherwise Inactive)` | Rows use comnum (0/1/2) to merge rows for multi-IP hosts. hostName is HTML-encoded. |
| Connected Devices: Action (Online / Pause) | two-button group per row | 'Resume' (label 'Online') \| 'Pause' | `action` | Shown only if appEnable=='TRUE' and isExtender=='FALSE'. Disabled when status!='1'. A click posts immediately to /1/Device/Hosts/Pause. |
| DHCP Reservation modal > Clients from DHCP Tables | table + Refresh button + per-row Add |  | `hostName, ip, macAddr` | Lists /1/Device/Hosts/{start} entries whose ip has no ':' (IPv4 only). Add is disabled unless status==1. Pager buttons *_r. |
| DHCP Reservation modal > Manually Add Client: Enter Client Name | text input #clientHost maxlength 64 |  | `hostName` | Must not be empty. Must be unique among reservations (case-insensitive). |
| Manually Add Client: Assign IP address | text input #clientIP |  | `ipAddr` | checkIpInput. Must not equal the LAN IP. Must be in the LAN subnet. Must be inside the DHCP pool [startip..endip]. Must be unique. Must not be used by a different connected host. |
| Manually Add Client: To this MAC address | text input #clientMac |  | `macAddr` | Format XX:XX:XX:XX:XX:XX (hex). Not 00:00:00:00:00:00 or FF:FF:FF:FF:FF:FF. Unique (case-insensitive). |
| Client Already Reserved list | rows: Client Name (disabled), Assign IP (editable), MAC (disabled), Remove |  | `hostName, ipAddr, macAddr` | Editing the IP sets renew='1'. Remove changes only the client list (no request); the change is committed by Save. |
| DHCP Reservation modal Save Changes / Close | #btnReserApply / dismiss |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_lan`


**Endpoints**

- [`GET /1/Device/DHCP/Lan`](fizz-modem-api.md#ep-get-1-device-dhcp-lan) — Load the private LAN and DHCP server settings, plus the CM/WAN/other-LAN subnets used for conflict checks.
- [`POST /1/Device/DHCP/1`](fizz-modem-api.md#ep-post-1-device-dhcp-1) — Save the private LAN IP, mask, DHCP on/off, lease and pool (and the Public LAN IP and mask).
- [`GET /1/Device/DHCP/Reservation`](fizz-modem-api.md#ep-get-1-device-dhcp-reservation) — Load the DHCP reservation list.
- [`POST(_method=PUT) /1/Device/DHCP/Reservation`](fizz-modem-api.md#ep-post-1-device-dhcp-reservation) — Replace the whole DHCP reservation table.
- [`GET /1/Device/Hosts/{start}`](fizz-modem-api.md#ep-get-1-device-hosts-start) — One page (10 entries) of connected devices, for the Connected Devices table and the 'Clients from DHCP Tables' list.
- [`POST(_method=PUT) /1/Device/Hosts/Pause`](fizz-modem-api.md#ep-post-1-device-hosts-pause) — Pause or resume Internet access for one connected device (parental pause).

<a id="page-basic_capability"></a>
## Basic > Gateway Function — `basic_capability`

**Title:** Capability (menu label: Gateway Function)  
**Description:** Turns the residential gateway (router) function on or off, picks the DOCSIS/LANasWAN/Auto WAN mode, the DOCSIS router mode (IPv4/IPv6/Dual), UPnP and SIP ALG, and (for MSO-type users) EasyConnect. Changing gateway on/off, the mode or the router mode reboots the modem. The UI shows a confirm dialog first: Disable gateway: 'Disable gateway will turn off all the residential gateway…?'. Enable gateway: 'Enable gateway will turn on all ... are you sure?' (also forces routerMode=Dualstack). Mode or router-mode change: 'Change this mode would reboot the modem, are you sure ?'. dict also has Basic_Capability_Help_Body_HNAP_UAB ('HNAP: A kind of network management function. USB: Enable….'), but the help modal does not use it.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Residential Gateway Function | button group Enabled/Disabled | ON \| OFF | `gatewayOnOff` | Hidden on Chita builds unless RgBridgeHidden=='false'. Has confirm dialogs. Turning it ON also sets routerMode='Dualstack'. Changing it reboots the modem. |
| DOCSIS or LANasWAN | button group DOCSIS / LANasWAN / Auto Select | docsis \| lanaswan \| auto (the GET may return 'disable', which hides this row) | `mode` | Hidden when gatewayOnOff=='OFF' or mode=='disable'. Confirm, then reboot. |
| DOCSIS Router Mode | button group IPv4 / IPv6 / Dual | Ipv4 \| Ipv6 \| Dualstack ('Alter' is commented out) | `routerMode` | Shown only when the gateway is ON and mode is 'docsis' or 'disable'. Confirm, then reboot. |
| UPNP | button group Enabled/Disabled | ON \| OFF | `uPnpOnOff` | Hidden when the gateway is OFF. |
| SIP ALG | button group Enabled/Disabled | ON \| OFF | `sipAlgOnOff` | Hidden when the gateway is OFF, modelName=='CODA-4582-TPIA', or on Chita builds. |
| EasyConnect | button group Enabled/Disabled | 'true' \| 'false' | `EasyConnectOnOff` | Shown only when showMSO=='true' (GET /1/Device/Users/Type returned Type '1'). Both buttons are disabled when the stored value is 'false', so the UI can only switch it off. At Save the value comes from the button state. |
| (never rendered, inside if(0)) HNAP / USB | button groups | ON \| OFF | `HnapOnOff, UsbOnOff` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_capability`


**Endpoints**

- [`GET /1/Device/Users/Type`](fizz-modem-api.md#ep-get-1-device-users-type) — Get the logged-in account type, used to decide whether to show the MSO-only EasyConnect row.
- [`GET /1/Device/Router/Capability`](fizz-modem-api.md#ep-get-1-device-router-capability) — Load the gateway capability settings.
- [`POST(_method=PUT) /1/Device/Router/Capability`](fizz-modem-api.md#ep-post-1-device-router-capability) — Save the capability settings. Can reboot the modem.

<a id="page-basic_pf"></a>
## Basic > Port Forwarding — `basic_pf`

**Title:** Port Forwarding Options  
**Description:** A master Enable/Disable switch for all port forwarding rules, which posts immediately. Below it is a paged table of rules (20 per page, at most 256 rules) with the columns Application Name, Public (port range), Private (port range), Protocol, Local IP Address, Remote IP Address, Status, Manage and Action (Remove). 'Add Rule' and 'Manage' open the modal 'Add a rule for port forwarding services by user'. Each Apply posts one rule. Remove opens a confirm modal ('Are you sure to delete this item ?' Cancel/Confirm, hard-coded English) and then posts a delete. There is no page-level Save. Rules with origin=='2' have Manage and Remove disabled.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| All Port Forwarding Rules | button group Enabled/Disabled | ON \| OFF | `allRulesOnOff` | Posts immediately on click. On Chita builds OFF also disables Add Rule. |
| Common Application | select #appNameSel | -SERVICES- (custom), AIM TCP 5190, BGP TCP 179, BOOTP-CLIENT UDP 68, BOOTP-SERVER UDP 67-68, CU-SEEME BOTH 7648, DNS BOTH 53, FINGER TCP 79, FTP TCP 20-21, H323 TCP 1720, HTTP TCP 80, HTTPS TCP 443, ICQ TCP 5190, IRC BOTH 6660-6669, NEWS TCP 144, NFS UDP 2049, NNTP TCP 119, POP3 TCP 110, PPTP TCP 1723, REAL-AUDIO TCP 7070, REXEC TCP 512, RLOGIN TCP 513, RTELNET TCP 107, RTSP BOTH 554, SFTP TCP 115, SMTP TCP 25, SNMP BOTH 161, SNMP-TRAPS BOTH 162, SQL-NET TCP 1521, SSH BOTH 22, STRMWORKS UDP 1558, TACACS UDP 49, TELNET TCP 23, TFTP UDP 69, VDOLIVE TCP 7000 |  | Client-side preset only. It fills appName, protocol, pubStart and pubEnd and locks those inputs. Its overlap check ignores the protocol. |
| Application Name | text input #appName maxlength 15 |  | `appName` | Required ('Application name cannot be null.'). Must match checkPFruleName: 1-64 chars of letters, digits and _-\!@#$%^&*()+=~`[]{}\|/'":;?,.<> or space ('Invalid Character in Application Name.'). Must be unique, case-insensitive, except on Chita ('Repeated application name is invalid.'). |
| Protocol | select #protocol | UDP \| TCP \| BOTH (shown as TCP/UDP) \| GRE \| ESP (GRE and ESP are hidden on TPIA builds) | `protocol` |  |
| Public Port Range | two text inputs #pubStart ~ #pubEnd |  | `pubStart, pubEnd` | Integers 1-65535 with no leading zeros ('Invalid port number.'). start<=end ('The port start should less than the end.'). Must not overlap another rule's public range when the protocols clash (same, or either is BOTH) ('Port range over lap.'). Empty gives 'The port number cannot be 0 or null.' |
| Private Port Range | two text inputs #priStart ~ #priEnd |  | `priStart, priEnd` | Same integer rules. When priStart changes, priEnd is set to priStart+(pubEnd-pubStart), capped at 65535. priEnd stays editable and the client does not enforce equal sizes. |
| Local IP Address | text input #localIpAddr maxlength 15 |  | `localIpAddr` | checkIpInput ('Invalid local IP address.'). Must not equal privateLan from Status ('Local IP is same with LAN IP.'). Must be in the privateLan/subMask subnet ('Local IP isn't in LAN IP address subnet.'). Required ('IP address cannot be null.'). |
| Remote IP Address | button group Any / Specific | Any \| Specific | `remoteOnOff` | Any sets remoteIpStar=0.0.0.0 and remoteIpEnd=255.255.255.255. The client sets 'Specific' when a loaded rule's range differs from that. |
| Remote IP Range | two text inputs #remoteIpStar ~ #remoteIpEnd (maxlength 15) |  | `remoteIpStar, remoteIpEnd` | Shown only for Specific. Any dotted quad 0-255 (checkIpInput 'hasReserve') ('Invalid remote IP address.'). start<=end ('Invalid remote IP range.'). |
| Rule Status | button group ON/OFF (name modalruleOnOff) | ON \| OFF | `ruleOnOff` |  |
| Apply / Close (modal) | buttons |  |  |  |
| Rules table Status column | text |  | `ruleOnOff` |  |
| Manage / Remove (per row) | buttons |  |  | Disabled when origin=='2'. |
| Pagination | page-number links |  |  | 20 rules per page. A click loads GET /1/Device/Router/PortForward?page=N. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_pf`


**Endpoints**

- [`GET /1/Device/Router/PortForward/Status`](fizz-modem-api.md#ep-get-1-device-router-portforward-status) — Read the master switch and the LAN IP and mask used to validate the local IP.
- [`POST /1/Device/Router/PortForward`](fizz-modem-api.md#ep-post-1-device-router-portforward) — Turn all port forwarding rules on or off.
- [`GET /1/Device/Router/PortForward/all`](fizz-modem-api.md#ep-get-1-device-router-portforward-all) — Load every PF rule (for duplicate and overlap checks) and the total. Page 1 is taken from it on the client.
- [`GET /1/Device/Router/PortForward`](fizz-modem-api.md#ep-get-1-device-router-portforward) — Load page n of the PF rules (20 per page).
- [`POST /1/Device/Router/PortForward`](fizz-modem-api.md#ep-post-1-device-router-portforward) — Add one port forwarding rule.
- [`POST /1/Device/Router/PortForward`](fizz-modem-api.md#ep-post-1-device-router-portforward) — Edit an existing port forwarding rule.
- [`POST /1/Device/Router/PortForward`](fizz-modem-api.md#ep-post-1-device-router-portforward) — Delete one port forwarding rule.
- [`POST(_method=PUT) /1/Device/Router/PortForward`](fizz-modem-api.md#ep-post-1-device-router-portforward) — UNREACHABLE legacy bulk save (saveAll). Its click binding is commented out. It documents an alternate batch format.

<a id="page-basic_pt"></a>
## Basic > Port Triggering — `basic_pt`

**Title:** Port Triggering Options  
**Description:** A master Enable/Disable switch for all port triggering rules, which posts immediately. Below it is a paged table (20 per page, at most 256 rules) with the columns Application Name, Trigger (port range), Target (port range), Protocol, Timeout(ms), Two-Way Status, Status, Manage and Action (Remove). The modal 'Port Triggering Add/Edit' adds or edits one rule per Apply. Remove asks 'Are you sure to delete this item ?' (Cancel/Confirm, hard-coded English) and then posts a delete.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| All Port Triggering Rules | button group Enabled/Disabled | ON \| OFF | `allRulesOnOff` | Posts immediately. |
| Application Name | text input #appName maxlength 15 |  | `appName` | Required ('Application name cannot be null.'). checkPFruleName charset ('Invalid Character in Application Name.'). Unique case-insensitive, excluding itself on edit ('Repeated application name is invalid.'). |
| Trigger Port Range | two text inputs #pubStart ~ #pubEnd |  | `pubStart, pubEnd` | 1-65535 integers, start<=end. Must not overlap other rules' trigger ranges unless one is TCP and the other UDP ('Port range over lap.'). |
| Target Port Range | two text inputs #priStart ~ #priEnd |  | `priStart, priEnd` | 1-65535 integers, start<=end. priEnd is auto-set to priStart+(pubEnd-pubStart), capped at 65535. |
| Protocol | select #protocol | BOTH \| TCP \| UDP | `protocol` | A new rule's default model value is 'Both' (mixed case), which matches no option. Unless the user changes the select, 'Both' is sent. |
| Timeout(ms) | text input #timeout maxlength 15 |  | `timeout` | Integer 50-30000 with no leading zeros ('Timeout set error[50-30000].'). Default '50'. Unit is ms per the column label. |
| Two-Way Status | button group ON/OFF | ON \| OFF (default ON) | `twowayOnOff` |  |
| Rule Status | button group ON/OFF (name modalruleOnOff) | ON \| OFF (default ON) | `ruleOnOff` |  |
| Apply / Close (modal), Manage / Remove (row), page links | buttons/links |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_pt`


**Endpoints**

- [`GET /1/Device/Router/PortTrigger/Status`](fizz-modem-api.md#ep-get-1-device-router-porttrigger-status) — Read the master switch for port triggering.
- [`POST /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-post-1-device-router-porttrigger) — Turn all port triggering rules on or off.
- [`GET /1/Device/Router/PortTrigger/all`](fizz-modem-api.md#ep-get-1-device-router-porttrigger-all) — All PT rules plus the total.
- [`GET /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-get-1-device-router-porttrigger) — Page n of the PT rules (20 per page).
- [`POST /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-post-1-device-router-porttrigger) — Add a PT rule.
- [`POST /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-post-1-device-router-porttrigger) — Edit a PT rule.
- [`POST /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-post-1-device-router-porttrigger) — Delete a PT rule.
- [`POST(_method=PUT) /1/Device/Router/PortTrigger`](fizz-modem-api.md#ep-post-1-device-router-porttrigger) — UNREACHABLE legacy bulk save (saveAll): model={"enable":...,"Rules_List":[...],"id":1}.

<a id="page-basic_dmz"></a>
## Basic > DMZ — `basic_dmz`

**Title:** DMZ Settings  
**Description:** Enables or disables the DMZ and sets the DMZ host IP. A 'Connected Devices' modal lists LAN hosts (10 per page, with a Refresh button); clicking a host's IP fills the DMZ Host field.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Enable DMZ | button group Enabled/Disabled | ON \| OFF | `enable` | Re-renders. When OFF the host input and the Connected Devices button are disabled. |
| DMZ Host | text input #dmzHostval |  | `host` | Copied into the model only at Save, and only when enable=='ON'. Required ('Without setting DMZ host!'). checkIpInput ('Invalid DMZ host IP address.'). != privateLan ('DMZ host IP is same with LAN IP!'). In the privateLan/subMask subnet ('DMZ Host IP isn't in LAN IP address subnet!'). Must not be the subnet's last host, or its first host when the LAN IP is the last host ('This DMZ host IP address reserved, please check.'). |
| Connected Devices | button -> modal table (Host Name, IP Address link, MAC Address, Type, Interface, Status) + Refresh + << < > >> |  | `hostName, ip, macAddr, addressSource, connectType, status` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_dmz`


**Endpoints**

- [`GET /1/Device/Router/DMZ`](fizz-modem-api.md#ep-get-1-device-router-dmz) — Read the DMZ settings.
- [`POST(_method=PUT) /1/Device/Router/DMZ`](fizz-modem-api.md#ep-post-1-device-router-dmz) — Save the DMZ settings.
- [`GET /1/Device/Hosts/{start}`](fizz-modem-api.md#ep-get-1-device-hosts-start) — Connected-devices list for choosing the DMZ host.

<a id="page-basic_landns"></a>
## Basic > DNS — `basic_landns`

**Title:** DNS Settings  
**Description:** Subtitle: 'Configure your DNS settings'. Sets the LAN DNS source, Auto or Manual. In Manual mode the user enters IPv4 DNS1/DNS2, picks the IPv6 DNS source (Auto/Manual) and, for Manual, IPv6 DNS1/DNS2. In Auto mode the DNS proxy controls appear (hidden if dnsProxyOnOff=='Unknow'): proxy on/off, domain suffix, and two proxy hostnames shown as '<name>.<suffix>'. Saving in Manual mode forces dnsProxyOnOff=OFF. This is the template Fizz's menu uses for Basic > DNS.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| DNS Obtain | button group Auto / Manual | ON = Auto \| OFF = Manual | `lanDnsOnOff` |  |
| DNS1 | text input (placeholder 'DNS IP address') |  | `landns1` | Manual only. Optional, but at least one of DNS1/DNS2 is required ('Need to set at least one IPv4 DNS server'). checkIpInput ('Invalid IP address.'). Must differ from DNS2 ('Repeated DNS server is invalid.'). Validated on blur. |
| DNS2 | text input |  | `landns2` | Same rules as DNS1. |
| IPv6 DNS Obtain | button group Auto / Manual | Auto \| Manual | `lanDnsV6Obtain` | Shown only in Manual (lanDnsOnOff=OFF). |
| IPv6 DNS1 / IPv6 DNS2 | text inputs |  | `landnsv6_1, landnsv6_2` | Shown when lanDnsV6Obtain=='Manual'. checkIpv6Address (an optional /prefix of 20-128 is accepted). At least one is required ('Need to set at least one IPv6 DNS server'). No repeats. |
| DNS Proxy Status | button group Enabled/Disabled | ON \| OFF (the GET may return 'Unknow', which hides the section) | `dnsProxyOnOff` | Visible only in Auto mode. |
| Domain Suffix | text input |  | `domainSuffix` | Shown when the proxy is ON. Disabled if domainEnable=='Disabled'. checkDomainName: exactly 'label.tld', where label is 1-63 alphanumerics or '-' (no '-' at either end) and tld is 2-63 letters. Errors _1/_2/_3. Length >63 gives error _4. Empty is allowed unless vendorName (from /1/Device/CM/Version) is 'CGO'. |
| Proxy Hostname1 / Proxy Hostname2 | text inputs (placeholder 'Host Name') + suffix label |  | `proxyName1, proxyName2` | Optional. /^[a-zA-Z0-9_]{1,127}$/ ('Invalid proxy hostname, only alphanumeric character and '_' is allowed.'). Must differ from each other ('Repeated proxy name is invalid.'). |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_landns`


**Endpoints**

- [`GET /1/Device/DNS`](fizz-modem-api.md#ep-get-1-device-dns) — Read the LAN DNS settings.
- [`GET /1/Device/CM/Version`](fizz-modem-api.md#ep-get-1-device-cm-version) — Get vendorName, which decides whether an empty Domain Suffix is allowed.
- [`POST(_method=PUT) /1/Device/DNS`](fizz-modem-api.md#ep-post-1-device-dns) — Save the LAN DNS settings.

<a id="page-wireless_basic"></a>
## Wireless > Basic Settings — `wireless_basic`

**Title:** Basic Settings (radio column) / Multiple SSID Settings (SSID column); tabs: 2.4G, 5G, WPS, Guest  
**Description:** Main Wi-Fi config page (wireless_basic.html + js/wireless_basic.js). Tab bar built at runtime: one tab per radio object from GET /1/Device/WiFi/Radios (labels = band: '2.4G','5G'), then a fixed 'WPS' tab and a 'Guest' tab (dict Wireless_Basic_Title_Guest). Radio tabs show the radio settings (h2 'Basic Settings') and an accordion of all SSIDs of that band (h2 'Multiple SSID Settings'). 'Save Changes' sends every changed radio/SSID object plus the guest object (if changed) in ONE batched POST to /1/Device/WiFi/Save. The WPS tab hides Save/Cancel; WPS start is an immediate action (POST /1/Device/WiFi/WPS). The Guest tab contains guest SSID settings plus captive-portal extras that only render when GuestSSID.portalmode=='ON' (max guests, login background image crop/upload modal, terms file download/upload). Any model with MeshEnable=='1' disables every input/select/button on the page (read-only when mesh is on). Unsaved-change tracking uses cookies isEdit (radios), isEdit1 (SSIDs), isEdit2 (guest), isEdit3 (WPS); the router asks 'You have unsaved changes, are you sure to leave page?' when any is '1'. Model detection on this unit: modelName starts with 'CODA-4680' so $.hitron.isCoda4680()=true, isChita()/isCoda5519()/isCoda5610()/isCoda4582()=false; option lists below are given for that case.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Tab bar: 2.4G / 5G / WPS / Guest | nav tabs | radio tabs from Radios[].band; 'WPS'; 'Guest' |  | Client-side only (global activeTab). Selecting WPS starts WPS polling; selecting another tab stops channel/WPS polling. |
| Wireless Enabled | ON/OFF button pair | ON \| OFF | `wlsOnOff (Radios object)` | When OFF, mode/bandwidth/channel/WPS controls are disabled. Toggling also sets client-only wlsEnable on every SSID of that band (stripped before save). |
| Wireless Mode | select | 2.4G (filtered by Radios.supportedMode letters): 0='802.11 b only' (b), 1='802.11 g only' (g), 2='802.11 n only' (n), 4='802.11 g/n mixed' (g+n), 3='802.11 b/g/n mixed' (b+g+n), 10='802.11 g/n/ax mixed' (ax). 5G on CODA-4680: 7='802.11 a only', 2='802.11 n only', 8='802.11 a/n mixed', 6='802.11 ac only', 9='802.11 a/n/ac mixed' (other models get 11='802.11 a/n/ac/ax mixed' instead of 9). | `wlsMode (Radios)` | On change: n_bandwidth is reset (2.4G: modes 0/1/5 -> '20MHZ', otherwise '20MHZ' if the saved value was 20MHZ else '20/40MHZ'; 5G: 7 -> '20MHZ', 6/9/11 -> '80MHZ', else '40MHZ'). For modes 2,3,4,6,8,9 every SSID of the band gets wmm='ON' and the WMM buttons are locked (wmmDisable=1; on reload modes 10 and 11 also lock). js/wireless_basic.js:235-268. |
| Channel Bandwidth | button group | '20MHZ' (hidden when wlsMode==6); '20/40MHZ' (2.4G, mode not 0/1/5); '40MHZ' (5G, mode!=7); '80MHZ' (5G, mode 6/9/11); '160MHZ' (5G, mode 11 only, disabled when wlsDfsOnOff=='OFF'; not offered on CODA-4680 since mode 11 is not offered) | `n_bandwidth (Radios)` | Row hidden when wlsMode is 0,1,5 or 7. Choosing 160MHZ also sets autoChannel='ON', wlsCurrentChannel='36' and 5G radio wlsChannel='36'. Server also may report '80+80MHZ'. |
| Wireless Channel | select + refresh button (#channelauto) | '0' = 'Auto (<wlsCurrentChannel>)'. 2.4G: 1-11, plus 12,13 if RegulatoryDomain=='JP', plus 14 if wifiChip=='mtlk' && JP. 5G (non-Chita branch): mode 11 & 160MHZ: 0, 36 (block 36..64), 100 (block 100..144). Modes 6/9/11 & 80MHZ: 0, 36 (36-40-44-48); if wlsDfsOnOff=='ON': 52 (52-64), 100 (100-112), JP: 116 (116-128) and 132 (132-144) only if wifiChip=='mtlk', non-JP: 132 (132-144); non-JP: 149 (149-161). Modes 6/9/11 & 40MHZ: 0,36,40,44,48; DFS ON: 52,56,60,64,100,104,108,112,116,(JP:120,124,128),132,136,140,(144 if mtlk or non-JP); non-JP: 149,153,157,161. Other modes (2,8) & 40MHZ: 0,36,44; DFS ON: 52,60,100,108,116,(JP:124),132,140,(JP&mtlk:144); non-JP: 149,157. Otherwise (20MHZ, mode 7): 0,36,40,44,48; DFS ON: 52,56,60,64,100,104,108,112,116,(JP:120,124,128),132,136,140,(144 if non-JP or mtlk); non-JP: 149,153,157,161,165. | `wlsChannel (Radios)` | For 80/160 MHz the value sent is the first channel of the block. When radio is OFF the select holds a hidden '0'. The refresh button only re-GETs /1/Device/WiFi/Radios (sets client flag channelauto='1' meanwhile, back to '0'). A second identical-condition 40MHZ branch (40,48,56,...) in the template is unreachable dead code. RegulatoryDomain comes from the Radios object; wifiChip from /1/Device/CM/Version. |
| WPS Enabled | ON/OFF button pair | ON \| OFF | `wlswpsOnOff (stored on the band's primary SSID object; Radios object and its clone are both updated so the radio is not marked dirty)` | Turning ON is refused with an alert if that band's primary SSID has encryptType 1/5/6 ('Please change the security mode! wep and tkip not support wps'), visible=='OFF' ('Please enable the broadcasting of the SSID!'), or securityMode=='21' ('Please change the Security Mode! WPA3-Personal don't support wps'). If the 2.4G primary SSID has bandsteer=='ON' the change is mirrored to both bands. When WPS is ON the primary SSID's encryptType is forced to '3' (AES) and TKIP choices are hidden (2.4G only when SecuMode==2; 5G always). Disabled when radio OFF. js/wireless_basic.js:147-217. |
| DFS (Chita models only) | ON/OFF | ON \| OFF | `wlsDfsOnOff` | Not rendered on CODA-4680 (isChita false). On Chita, choosing OFF sets 5G wlsChannel='0'. DFS is set on Wireless > Advanced for this model. |
| Country Region | select (dead code, if(0)) | 0 = North American | `countryRegion` | Never rendered. |
| SSID accordion header | accordion | 2.4G: id 1='2.4G Primary SSID', id 3='2.4G Secondary SSID', other='2.4G Multiple SSID'; 5G: id 2='5G Primary SSID', id 4='5G Secondary SSID', id 6='5G Multiple SSID', other='5G Multiple SSID'+(id-4) | `id, band` | Only SSIDs whose band equals the active tab are shown. SSID id 3 is the 'EasyConnection' SSID: saving with it enabled is blocked. |
| Network Name (SSID) | text, maxlength 32 |  | `ssidName (SSIDs object)` | Stored/sent as encodeURIComponent(value); displayed with decodeURIComponent. Validation: not empty ('SSID name must be set.'), UTF-8 byte length <= 32 via String.gblen() ('SSID name is too long(max length is 32).'), no leading/trailing space ('SSID cannot start or end with space.'). Disabled when enable=='OFF' or wlsEnable=='OFF'. |
| Enable | ON/OFF | ON \| OFF | `enable (SSIDs)` | Disabled when the radio is off (wlsEnable=='OFF'). |
| Broadcast SSID | ON/OFF | ON \| OFF | `visible (SSIDs)` | Setting OFF on a primary SSID while its band's WPS is ON alerts 'Warning:Disables the SSID will disable the 2.4G WPS' (or 5G) and turns that radio's wlswpsOnOff OFF (both radios if bandsteer ON). |
| WMM(QOS) | ON/OFF | ON \| OFF | `wmm (SSIDs)` | Locked (wmmDisable=='1', client-only) for 11n/ac/ax modes. |
| Security Mode | select name=selSecMode (not itself sent) | CODA-4680: 'Open' (value open -> SecuMode 0, authMode 0, encryptType 0); 'WPA-Personal' (value wpa2-personal -> SecuMode 2, authMode 3, encryptType 3); 'WPA3-Personal' (wpa3-personal -> 4, 9, 3); 'WPA2-WPA3-Personal' (wpa2-wpa3-personal -> 5, 10, 3). CODA-5519 additionally: 'WPA2-Personal' (2,3,3), 'WPA-WPA2-Personal' (wpa-wpa2-personal -> 2,4,3). Legacy/dead: WEP (SecuMode 1), WPA-Enterprise (SecuMode 3). | `SecuMode + authMode + encryptType (SSIDs)` | If passPhrase is empty it is filled with the SSID's defaultKey. Choosing WPA3-Personal on SSID id 1/2 while that radio's WPS is ON asks 'Turn to WPA3 will turn off 2.4G WPS, are you sure?' (5G variant) and sets wlswpsOnOff OFF. CODA-5610 only: Open asks 'Warning:Selecting Open Mode will enable a wifi network…?'. |
| Auth Mode | select name=selAuthMode | SecuMode 2: 2='WPA-PSK', 3='WPA2-PSK', 4='Auto (WPA-PSK or WPA2-PSK)'; SecuMode 4: 9='WPA3-PSK'; SecuMode 5: 10='WPA2-WPA3-PSK'; (SecuMode 3: 5='WPA', 6='WPA2') | `authMode (int)` | Hidden on CODA-5519 and when SecuMode is 0. Empty passPhrase is replaced by defaultKey. |
| Encrypt Mode | select name=selEncType | SecuMode 2: 3='AES', 2='TKIP', 4='TKIP/AES' (TKIP and TKIP/AES hidden when hiddenWepAtkip=='Hidden', i.e. WPS ON on a primary SSID); SecuMode 4/5: 3='AES'; (SecuMode 3: 2,4,3) | `encryptType` | Sent as the string option value. Hidden when SecuMode==0. |
| Password | text (type=password if passMsoHidden=='1'), maxlength 64 |  | `passPhrase` | Shown for SecuMode 2/4/5. Sent as escape(value) (JS escape encoding); displayed with unescape. Validation: not empty ('Please set a password.'), length >= 8 ('Password must contain at least 8 characters.'), length <= 63 ('Password is too long.'; so a 64-hex PSK is rejected), only chars 0x20-0x7E ('Password has Invalid Character.'), no leading/trailing whitespace ('Password cannot start or end with space.'). |
| Auth server address/port/shared secret/inactive time (WPA-Enterprise, legacy) | text |  | `authServerAddress, authServerPort, authServerSecret, maxInactiveTime` | Only rendered if SecuMode==3, which cannot be selected on this firmware. |
| Band-steering mirroring (implicit) | none |  | `bandsteer` | If the edited SSID is primary and bandsteer=='ON', ssidName, enable, visible, authMode, encryptType, securityMode, passPhrase, SecuMode are copied to the other band's primary SSID; on save the SSID at list index 1 (5G primary) is then omitted from the batch. |
| WPS Method | button pair PBC / PIN | PushButton \| PIN | `wlsWpsMethod (WPS object)` | Disabled unless wlswpsOnOff=='ON' and wlsWpsStatus=='Not Used'. |
| Client PIN | text maxlength 8 + 'Start' button (#btnStartPin) |  | `wlsWpsClientPin` | Only when method PIN. Must match /^([0-9]{4}){1,2}$/, not '0000'/'00000000', and pass the WPS checksum (weights 3,1,3,... applied right-to-left to all digits but the last; check digit = (10 - sum%10)%10) - applied to 4-digit PINs too. Error text 'Invalid checksum.' |
| Push Button | button #btnStartPBC |  |  | Starts PBC session (method PushButton). |
| WPS Status | text + progress bar | Not Used \| In Progress \| (Success \| Failed per dict) | `wlsWpsStatus, wlsWpsTimeElapsed` | Progress bar width = wlsWpsTimeElapsed/1.2 % (~120 s window). |
| Enable Guest Network | ON/OFF | ON \| OFF | `enable (GuestSSID object)` |  |
| Guest Network Name (SSID) | text maxlength 32 |  | `ssidName (GuestSSID)` | Same SSID validation as above; stored encodeURIComponent'd. |
| Guest Network Name (SSID) 5G | text maxlength 32 |  | `ssidName5G (GuestSSID)` | Same validation; encodeURIComponent'd. |
| Guest Network Password | text/password (passMsoHidden=='1') maxlength 64 |  | `pswd (GuestSSID)` | escape()'d. Length 8-63, chars 0x20-0x7E, no leading/trailing whitespace (no explicit empty check). |
| Max Guest Allowed | select | '1'..'50' | `adminGuestAccProvider (GuestSSID)` | Only when portalmode=='ON'. |
| Guest Login Background Image | button 'Configuration' -> modal #CropTable (file input, Upload button, New/Current image previews) |  |  | Only when portalmode=='ON'. File must have MIME image/*; Cropper.js aspectRatio 3; cropped to 410x200 JPEG quality 0.8; server rejects >70KB. |
| Guest Login Terms File Download | link button 'Download' |  |  | href=/1/Device/WiFi/Download (portalmode ON only). |
| Guest Login Terms File Upload | file input name=file + 'Upload' button |  |  | Client checks: a file selected ('Please select a file to upload.'), name ends with '.txt' ('Please select a file(*.txt) to upload.'), size < 4096 bytes ('The file is too big.'); confirm 'Uploading the file will overwrite the current terms and…?'. |
| Save Changes / Cancel / Help | buttons |  |  | Save -> batched POST /1/Device/WiFi/Save; Cancel -> re-GET Radios, SSIDs, WPS, GuestSSID; Help -> #myModal. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help wireless_basic`


**Endpoints**

- [`GET /1/Device/WiFi/Radios`](fizz-modem-api.md#ep-get-1-device-wifi-radios) — Per-radio basic settings (one object per band).
- [`GET /1/Device/WiFi/SSIDs`](fizz-modem-api.md#ep-get-1-device-wifi-ssids) — All SSIDs (both bands) with security settings.
- [`GET /1/Device/WiFi/WPS`](fizz-modem-api.md#ep-get-1-device-wifi-wps) — WPS session state.
- [`GET /1/Device/WiFi/GuestSSID`](fizz-modem-api.md#ep-get-1-device-wifi-guestssid) — Guest network settings.
- [`POST(_method=PUT) /1/Device/WiFi/Save`](fizz-modem-api.md#ep-post-1-device-wifi-save) — Apply all Basic/SSID/Guest changes in one batch.
- [`POST(_method=PUT) /1/Device/WiFi/WPS`](fizz-modem-api.md#ep-post-1-device-wifi-wps) — Start a WPS session (PBC or PIN).
- [`POST /1/Device/WiFi/TermsUpload`](fizz-modem-api.md#ep-post-1-device-wifi-termsupload) — Upload guest captive-portal terms & conditions text file (overwrites current).
- [`GET /1/Device/WiFi/Download`](fizz-modem-api.md#ep-get-1-device-wifi-download) — Download current guest login terms file.
- [`GET /webpages/guest/app/controllers/guest_terms.php`](fizz-modem-api.md#ep-get-webpages-guest-app-controllers-guest-terms-php) — Fetch current guest-login background image for preview.
- [`POST /1/Device/WiFi/GuestSSID/BackImage`](fizz-modem-api.md#ep-post-1-device-wifi-guestssid-backimage) — Upload new guest-login background image.

<a id="page-wireless_access"></a>
## Wireless > Access Control — `wireless_access`

**Title:** Wireless Client Filter  
**Description:** Subtitle: 'You can block/allow the wireless access for specified devices here'. Top table 'Connected Devices' (loaded on demand with the 'Show' button, which then becomes 'Refresh'): only hosts whose connectType contains 'WiFi'; columns Host Name, IP Address, MAC Address, Type, Interface, Status ('Active'), Action ('Manage'). Second table 'Managed Wireless Clients' with 'Block Rules' selector (Allow All / Allow Listed / Block Listed) and the managed list (Host Name, MAC Address, Manage). 'Add Managed Device' opens the 'Manage Device' modal (also auto-loads connected devices). Add/Manage/remove only change the client-side list; 'Save Changes' posts the block type and the complete rule list in one request. The Help button shows the generic 'Device Filter Setting Guide' text (shared with Security > Device Filter). MeshEnable=='1' disables all controls.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Connected Devices (Show/Refresh) | button + read-only table |  | `Hosts_List[] hostName, ip, macAddr, addressSource, connectType, comnum` | Only rows with connectType containing 'WiFi'. Columns: Host Name (unescape(hostName)), IP Address (ip), MAC Address (upper-cased), Type (addressSource), Interface (connectType), Status (always 'Active'), Action 'Manage'. comnum >1 = first row of a multi-IP device (rowspan), 0 = continuation row, 1 = single. |
| Block Rules | 3-button group | Allow All \| Allow Listed \| Block Listed | `blockType (AccessControl/Status object)` | 'Allow Listed' refused with 'Please add a device to the managed list first.' when the managed list is empty. |
| Managed Wireless Clients list | table rows with 'Manage' button |  | `Rules_List[] hostName, macAddr` |  |
| Add Managed Device | button |  |  | Refused with 'The rule list has reached the max number.' when list length > 256 (Apply refuses when > 128). |
| Host Name (Manage Device modal) | text maxlength 64 |  | `hostName` | Lower-cased; must match checkServiceNameWithSpecial /^[\w-\\!@#$%^&*()+=~`[\]{}\|/'":;?,.<> ]{1,64}$/ ('Invalid host name.'); unique case-insensitively in the list ('Repeated Host name is invalid.'); stored escape()'d. Disabled when the entry comes from Connected Devices (allowChange=false). |
| MAC Address (Manage Device modal) | text |  | `macAddr` | Upper-cased; XX:XX:XX:XX:XX:XX hex, not 00:00:00:00:00:00 or FF:FF:FF:FF:FF:FF ('Invalid MAC address.'); unique ('Repeated MAC Address is invalid.'). |
| Device Managed | YES/NO buttons | YES \| NO | `managed` | YES + Apply adds/updates the entry; NO + Apply removes it from the list (model.destroy() after unsetting id -> no HTTP request, client-side removal only). Entries opened from Connected Devices default to NO and get hostName '<host>_<mac>' if the hostname already exists. |
| Save Changes / Cancel / Help | buttons |  |  | Cancel re-GETs Status and rule list. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help wireless_access`


**Endpoints**

- [`GET /1/Device/WiFi/AccessControl/Status`](fizz-modem-api.md#ep-get-1-device-wifi-accesscontrol-status) — Current wireless filter mode.
- [`GET /1/Device/WiFi/AccessControl`](fizz-modem-api.md#ep-get-1-device-wifi-accesscontrol) — Managed wireless client list.
- [`GET /1/Device/Hosts`](fizz-modem-api.md#ep-get-1-device-hosts) — Connected LAN/WLAN hosts (for picking devices).
- [`POST(_method=PUT) /1/Device/WiFi/AccessControl`](fizz-modem-api.md#ep-post-1-device-wifi-accesscontrol) — Save filter mode and the full managed list.

<a id="page-wireless_advanced"></a>
## Wireless > Advanced — `wireless_advanced`

**Title:** Wireless Advanced Settings  
**Description:** Subtitle 'Configure wireless advanced setting'. Band tabs (2.4G/5G) built from GET /1/Device/WiFi/Radios/Advanced. Per band (non-Chita): IGMP Snooping and the Wi-Fi Site Survey / Wireless Clients buttons only if showMSO=='true'; Band Steering (Enabled/Disabled[/Hybrid when hybridWebEnable=='ON']); DFS (5G only); Support 802.11R. Save posts both band objects in one array. Site Survey triggers a scan (POST) then polls results into the 'Survey Wireless Info' modal; Wireless Clients loads the client list of the active band into the 'Wireless Clients' modal. A WMM configuration modal exists but its button is inside if(0) (dead) and its save is broken. Band-steering change shows an informational confirmation modal (text below); Hybrid transitions state the gateway will reboot. MeshEnable=='1' disables everything.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Band tabs 2.4G / 5G | nav tabs |  | `band` | Shown when the Advanced list has >1 entry. Client stores active band in each object's 'active' key (sent on save). |
| IGMP Snooping | Enabled/Disabled buttons | ON \| OFF | `igmpSnoop` | Only when showMSO=='true'. |
| Wi-Fi Site Survey | button 'Wireless Survey' (#wlsSurvey) |  |  | Only when showMSO=='true'; disabled when wlsOnOff!='ON'. Triggers survey of the active band. |
| Wireless Clients | button (#wlsStInfo) |  |  | Only when showMSO=='true'; disabled when wlsOnOff!='ON'. Opens client list modal for the active band. |
| Band Steering | button group | Enabled -> bandsteering='ON', hybrid='OFF'; Disabled -> bandsteering='OFF', hybrid='OFF'; Hybrid (only if hybridWebEnable=='ON', not CODA-5519) -> bandsteering='OFF', hybrid='ON' | `bandsteering + hybrid (set on BOTH band objects)` | Confirmation modal shown for Hybrid selection, for any change when previously hybrid (hybrid_pre=='ON'), and always on deployment 'ROGERS'. Modal 'Confirm' only closes it; Save still required. |
| DFS (5G tab only) | Enabled/Disabled buttons | ON \| OFF | `wlsDfsOnOff` | Choosing OFF changes any band object with n_bandwidth=='160MHZ' to '80MHZ'. |
| Support 802.11R | Enabled/Disabled buttons | Enabled \| Disabled | `enable11R (set on both bands)` | Disabled when wlsOnOff!='ON'. |
| Survey results table | modal table |  | `APs_List[] wlsChannel, ssidName, bssid, security, signal, wmode, wps` | The column titled 'Broadcast SSID' actually displays bssid. ssidName decoded with decodeURIComponent if wifiChip=='qca' else unescape. RSSI shown as '<signal>dBm'. |
| Wireless Clients modal: SSID | select |  | `SSIDs_List[].ssidName (active band)` | Filters rows by client.ssid (compares upper-cased escape(selected)). |
| Wireless Client List | modal table |  | `Client_List[] hostname, mac, aid, rssi, br, pm, ch, bw, ssid` | hostname replaced from /1/Device/Hosts by MAC match. DataRate column omitted on CODA-5519. |
| Dead (if(0)) controls | various |  | `bgMode, n_bandwidth, n_coexistence, n_OperatingMode, n_GuardInterval, n_mcs, n_rdg, n_amsdu, n_autoba, n_badecline, tx_stream, rx_stream, wlsDcsOnOff, WMM Configuration button` | Never rendered on this firmware. |
| Save Changes / Cancel / Help | buttons |  |  | Cancel re-GETs /1/Device/WiFi/Radios/Advanced. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help wireless_advanced`


**Endpoints**

- [`GET /1/Device/WiFi/Radios/Advanced`](fizz-modem-api.md#ep-get-1-device-wifi-radios-advanced) — Advanced per-radio settings.
- [`POST(_method=PUT) /1/Device/WiFi/Radios/Advanced`](fizz-modem-api.md#ep-post-1-device-wifi-radios-advanced) — Save advanced settings for both radios.
- [`POST(_method=PUT) /1/Device/WiFi/Radios/Survey/{radio}`](fizz-modem-api.md#ep-post-1-device-wifi-radios-survey-radio) — Start a Wi-Fi site survey (neighbour AP scan) on one radio.
- [`GET /1/Device/WiFi/Radios/Survey/{radio}`](fizz-modem-api.md#ep-get-1-device-wifi-radios-survey-radio) — Survey results / progress.
- [`GET /1/Device/WiFi/Client/SSIDs`](fizz-modem-api.md#ep-get-1-device-wifi-client-ssids) — SSID list for the Wireless Clients modal.
- [`GET /1/Device/WiFi/Client/{radio}`](fizz-modem-api.md#ep-get-1-device-wifi-client-radio) — Associated wireless stations of one radio.
- [`GET /1/Device/Hosts`](fizz-modem-api.md#ep-get-1-device-hosts) — Resolve station MACs to host names.
- [`GET /webpages/data/getWmminfo.asp`](fizz-modem-api.md#ep-get-webpages-data-getwmminfo-asp) — Legacy WMM parameter read (dead UI).

<a id="page-admin_management"></a>
## Admin > Management — `admin_management`

**Title:** Setting Username and Password  
**Description:** Subtitle: "You can change your password here" (subtitle removed on Chita builds). Lets you change a web-UI account's password, its username, and the session idle timeout. The account list comes from GET /1/Device/Users/Manage, and its first entry is the logged-in account. The New Username row is hidden when the list has only one entry. When the logged-in user has usertype==1 (MSO), the Old Password row shows only while the first entry (self) is selected. The Cancel button (span id Button_Cancel) re-fetches the list and clears all inputs.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Username | select #adminUsername (name=administrationUsername) | one <option> per element of GET /1/Device/Users/Manage (text = adminUsername); index 0 preselected = logged-in user | `adminUsername` | Changing the selection clears inputs and sets model.adminUsername. admin_management.html:30, js/admin_management.js:291-304 |
| New Username | text #txtNewUsername maxlength=127, placeholder 'Enter New Username' |  | `NewUsername` | Must match /^[\w-]+$/ (error 'Username has invalid character.'). The value is sent through JS escape(). Not sent when the row is hidden (only one account). Required when the logged-in usertype==1 and you change a password or username. admin_management.html:84, js:57-68,179-186 |
| Old Password | password #txtOldPassword maxlength=63, placeholder 'Enter Old Password' |  | `oldPassword` | Required, at least 8 chars, no leading or trailing space. It is removed from the payload when an MSO user (usertype 1) edits another account (reload==0). The value is escape()d. js:215-240 |
| New Password | password #txtNewPassword maxlength=63, placeholder 'Enter New Password' |  | `newPassword` | 8-63 chars. Every char code must be 32..126 ($.hitron.checkSsidPassphrase). Cannot start or end with a space. The value is escape()d. Errors: 'Please set a password.', 'Password must contain at least 8 characters.', 'Password has Invalid Character.', 'Password cannot start or end with space.' js:69-84,188-206 |
| Confirm New Password | password #txtNewPasswordConfirm maxlength=63 |  | `newPasswordConfirm` | Must equal newPassword (error 'Confirm New Password is different from New Password.'). js:208-212 |
| Idle Time | select #selIdelTime (name=idleTime) | 60='1 Minute', 300='5 Minutes', 600='10 Minutes', 1200='20 Minutes', 1800='30 Minutes', 3600='1 Hour', 7200='2 Hours' (seconds) | `idleTime` | Initial value is taken from GET idleTime. admin_management.html:130-138 |
| Save Changes / Cancel / Help | buttons #btnApply / #cancel / a[href=#myModal] |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_management`


**Endpoints**

- [`GET /1/Device/Users/Manage`](fizz-modem-api.md#ep-get-1-device-users-manage) — List the web-UI accounts and the current idle timeout
- [`POST /1/Device/Users/Manage`](fizz-modem-api.md#ep-post-1-device-users-manage) — Change an account's password/username and/or the idle timeout

<a id="page-admin_diag"></a>
## Admin > Diagnostics — `admin_diag`

**Title:** Diagnostics  
**Description:** Subtitle: "You can diagnose your network with ping and traceroute here." (removed on Chita). Runs Ping, Traceroute and (when enabled) an iperf3 SpeedTest against an IPv4 address or domain, then polls for text output. It can also run a Wi-Fi Site Survey that opens a modal list of nearby APs. The row label is 'Destination (IP or domain)', or 'Destination IP' when /1/Device/Router/Capability.routerMode == 'Bridge'.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Wi-Fi Site Survey | button #wlsSurvey 'Wireless Survey' |  |  | Rendered only when DiagInfo.gatewayOnOff=='ON', DiagInfo.opensyncState=='false' and the build is not Chita (admin_diag.html:130-145) |
| Destination (IP or domain) / Destination IP | text #testInput (default '0.0.0.0') |  | `TestIpAddress (+ inputIp)` | The value is trimmed. IPv4 must pass the regex and then $.hitron.checkIpInput (first octet 1-223, last 1-254, no leading zeros), giving inputIp=1. Otherwise any leading 'http://', 'https://' or 'ftp://' is stripped and the rest must match lowercase /^([a-z0-9]+(-[a-z0-9]+)*\.)+[a-z]{2,}$/, giving inputIp=0. IPv6 is not accepted. Errors 'Invalid IP address.' and 'Invalid domain name.' |
| Ping | button #btnPing |  |  |  |
| Traceroute | button #btnTracert |  |  |  |
| SpeedTest | button #btnSpeedtest |  |  | Shown only if DiagInfo.speedTestOnOff=='ON'. The input must be an iperf3 URL such as 'iperf3://<ipv4\|domain> -t 10 ...'. See the Speedtest endpoint. |
| Abort | button #btnCancel |  |  | Stops polling and posts to /Cancel |
| Result | div #diagResult |  |  | Shows response 'text' with newlines turned into <br> |
| Survey Wireless Info (modal #SurveyModal) | table + Refresh button #btnRefresh |  |  | Columns: Channel ID=wlsChannel, SSID=unescape(ssidName), BSSID=bssid, Security=security, Signal(%)=signal, W-MODE=wmode, WPS=wps (extch and nt columns are commented out) |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_diag`


**Endpoints**

- [`GET /1/Device/Router/Capability`](fizz-modem-api.md#ep-get-1-device-router-capability) — Get the router mode to choose the destination label and Help body
- [`GET /1/Device/Diagnostics/DiagInfo`](fizz-modem-api.md#ep-get-1-device-diagnostics-diaginfo) — Feature flags for the Diagnostics page
- [`POST(_method=PUT) /1/Device/Diagnostics/Ping`](fizz-modem-api.md#ep-post-1-device-diagnostics-ping) — Start a ping test
- [`POST(_method=PUT) /1/Device/Diagnostics/TraceRoute`](fizz-modem-api.md#ep-post-1-device-diagnostics-traceroute) — Start a traceroute
- [`POST(_method=PUT) /1/Device/Diagnostics/Speedtest`](fizz-modem-api.md#ep-post-1-device-diagnostics-speedtest) — Start an iperf3 speed test
- [`POST(_method=PUT) /1/Device/Diagnostics/Cancel`](fizz-modem-api.md#ep-post-1-device-diagnostics-cancel) — Abort the running ping/traceroute/speedtest
- [`GET /1/Device/Diagnostics/{test}`](fizz-modem-api.md#ep-get-1-device-diagnostics-test) — Poll the output of the running or last test. {test} = Ping \| TraceRoute \| Speedtest, the same URL that was POSTed.
- [`POST(_method=PUT) /1/Device/WiFi/Radios/Survey`](fizz-modem-api.md#ep-post-1-device-wifi-radios-survey) — Start a Wi-Fi site survey (neighbouring AP scan)
- [`GET /1/Device/WiFi/Radios/Survey`](fizz-modem-api.md#ep-get-1-device-wifi-radios-survey) — Read the survey result or its running state

<a id="page-admin_backup"></a>
## Admin > Backup — `admin_backup`

**Title:** Backup Your Settings  
**Description:** Subtitle: "You can backup your settings to a local…." (removed on Chita). Row 1 "Backup your settings locally": a link button 'Backup'. Row 2 "Restore settings from a local file": a file input and a 'Restore' button. The restore flow is upload, then restore, then reboot. It uses lib/ajaxfileupload.js, which submits a hidden multipart form into a hidden iframe.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Backup your settings locally | <a class=btn href="/1/Device/Router/Backup"> 'Backup' |  |  | A plain browser navigation/download, not AJAX (admin_backup.html:17) |
| Restore settings from a local file | input type=file #file name=file + button #Button_Restore 'Restore' |  |  | The file name must end with '.cfg' (case-sensitive lastIndexOf check). Errors: 'Please select a file to upload.' and 'Please select a file(*.cfg) to upload.' A confirm() dialog asks: 'Restoring from backup file will overwrite current settings and…?' |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_backup`


**Endpoints**

- [`GET /1/Device/Router/Backup`](fizz-modem-api.md#ep-get-1-device-router-backup) — Download the encrypted configuration backup file (.cfg)
- [`POST /1/Device/Router/Backup/Upload`](fizz-modem-api.md#ep-post-1-device-router-backup-upload) — Upload a .cfg backup to the gateway (step 1 of restore)
- [`POST /1/Device/Router/Backup/Restore`](fizz-modem-api.md#ep-post-1-device-router-backup-restore) — Apply the uploaded config file (step 2)
- [`POST /1/Device/CM/Reboot`](fizz-modem-api.md#ep-post-1-device-cm-reboot) — Reboot after a config restore (step 3)
- [`POST /1/Device/Router/Backup/Restore`](fizz-modem-api.md#ep-post-1-device-router-backup-restore) — Chita-only alternative: upload and restore in one multipart request

<a id="page-admin_timesetting"></a>
## Admin > Time Setting — `admin_timesetting`

**Title:** Time Setting  
**Description:** Subtitle: "You can setup the SNTP Client. The ToD…." Warning: "If enabled SNTP Client, Users must assign a…." (both removed on Chita). SNTP client on/off, time zone, NTP server, DST toggle, and the read-only POSIX TZ string. ToD controls exist in the template but are wrapped in if(0), so they never render.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| SNTP Function | button group Enabled/Disabled | ON \| OFF | `sntpOnOff` |  |
| SNTP Time Zone | select #sntpTimeZone (rendered only when sntpOnOff=='ON') | Format '<index>_<variant>_<dstSupported>'. 0_1_0 UTC-12:00 International Date Line West, Kwajalein; 1_1_0 UTC-11:00 Midway Island, Samoa; 2_1_0 UTC-10:00 Hawaii; 2_2_1 UTC-10:00 Aleutian; 3_1_1 UTC-09:00 Alaska; 4_1_1 UTC-08:00 Pacific Time(US & Canada); 5_1_0 UTC-07:00 Arizona; 5_2_1 UTC-07:00 Mountain Time(US & Canada); 6_1_1 UTC-06:00 Mexico; 6_2_1 UTC-06:00 Central Time(US & Canada); 7_1_0 UTC-05:00 Colombia, Eastern Time, Indiana(East); 7_2_1 UTC-05:00 Eastern Time(US & Canada); 8_1_0 UTC-04:00 Bolivia, Venezuela; 8_2_1 UTC-04:00 Atlantic Time(Canada), Brazil West; 10_1_1 UTC-03:00 Brazil East, Greenland; 11_1_1 UTC-02:00 Mid-Atlantic; 12_1_1 UTC-01:00 Azores; 13_1_0 UTC+00:00 Gambia, Liberia, Morocco (not on Chita); 13_2_1 UTC+00:00 Greenwich Mean Time: Dublin, London, Lisbon; 14_1_0 UTC+01:00 Tunisia (not on Chita); 14_2_1 UTC+01:00 France, Germany, Italy; 15_1_0 UTC+02:00 South Africa; 16_1_0 UTC+03:00 Iraq, Jordan, Kuwait; 17_1_0 UTC+04:00 Armenia; 18_1_0 UTC+05:00 Pakistan, Russia; 20_1_0 UTC+06:00 Bangladesh, Russia; 21_1_0 UTC+07:00 Thailand, Russia; 22_1_0 UTC+08:00 Shanghai, Hong Kong, Australia Western; 22_2_0 UTC+08:00 Taipei, Singapore; 23_1_0 UTC+09:00 Japan, Korea, South Australia; 24_1_0 UTC+10:00 Guam, Russia; 24_2_1 UTC+10:00 Sydney; 25_1_0 UTC+11:00 Solomon Islands; 26_1_1 UTC+12:00 Auckland, Fiji, Kamchatka; 0_0_0 Other | `sntpTimeZone` | 9_1_1 (UTC-03:30 Newfoundland) and 19_1_0 (UTC+05:30 Bombay, Kalkutta, Madras) are recognised by the read-only Current Time Zone display but are missing from the dropdown. The third segment ==1 shows the DST row. |
| Assign SNTP Server | text #sntpSrvName |  | `sntpSrvName` | Valid if it matches lowercase /^([_a-z0-9]+(-[a-z0-9]+)*\.)+[a-z]{2,}$/, or if it is IPv4 per $.hitron.checkWANIpInput (first octet 1-223, last 1-254) with a first octet other than 127. Error 'Invalid SNTP Server.' |
| Automatically adjust for daylight saving | button group Enabled/Disabled (row #autoDaylight) | ON \| OFF | `daylightOnOff` | Visible only when sntpTimeZone.split('_')[2]==1 |
| Current Time Zone | read-only (shown when SNTP is OFF) |  | `currentTimeZone` | Same '<i>_<v>_<d>' coding. For example, Fizz's 'UTC-05:00 Eastern Time(US & Canada)' is 7_2_1. |
| Posix Time zone | read-only |  | `sntpPosixTimeZone` |  |
| ToD Function / ToD Time Zone | hidden (template if(0)) |  | `todOnOff / todTimeZone` | Never rendered. Option values look like '-5 2 1'. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_timesetting`


**Endpoints**

- [`GET /1/Device/Time`](fizz-modem-api.md#ep-get-1-device-time) — Read the SNTP/time-zone configuration
- [`POST(_method=PUT) /1/Device/Time`](fizz-modem-api.md#ep-post-1-device-time) — Save the SNTP settings

<a id="page-admin_usb"></a>
## Admin > USB Storage — `admin_usb`

**Title:** Shared Disks (menu: USB Storage)  
**Description:** Enables or disables Samba sharing of USB disks on the LAN, lists the mounted shares, and lets you eject one. The Cancel button (#btnRefresh) re-fetches both lists.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Shared Status | button group Enabled/Disabled | ON \| OFF | `btnSmbOnOff` |  |
| No. | table cell |  | `id (device list)` |  |
| Disk | table cell |  | `lanAddr, path, shareName` | Rendered as 'file://' + lanAddr + '/' + path + shareName |
| Action: Eject | button #removeDev per row |  | `removeDev` |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_usb`


**Endpoints**

- [`GET /1/Device/USB`](fizz-modem-api.md#ep-get-1-device-usb) — Read the Samba share enable state
- [`GET /1/Device/USB/List`](fizz-modem-api.md#ep-get-1-device-usb-list) — List the mounted USB partitions/shares
- [`POST(_method=PUT) /1/Device/USB`](fizz-modem-api.md#ep-post-1-device-usb) — Enable or disable USB/Samba sharing
- [`POST(_method=PUT) /1/Device/USB/Eject`](fizz-modem-api.md#ep-post-1-device-usb-eject) — Safely unmount/eject a USB share

<a id="page-admin_devreboot"></a>
## Admin > Device Reset — `admin_devreboot`

**Title:** Device Reset  
**Description:** Subtitle: "You can reset all your settings to factory…." (removed on Chita). Row 'Reboot Device' has a [Reboot] button. Row 'Restore Factory Default Settings' has a [Factory Reset] button. Both actions use the same endpoint, POST /1/Device/CM/Reboot. Which action runs depends only on the model key: {"reboot":"1"} reboots and {"factoryReset":"1"} factory-resets. Admin > Backup also uses this endpoint with {"restoreReset":"1"}.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Reboot Device | button #reboot (name=reboot) 'Reboot' |  | `reboot` | confirm('Reboot modem?') |
| Restore Factory Default Settings | button #factoryReset (name=factoryReset) 'Factory Reset' |  | `factoryReset` | confirm('Factory reset will wipe all the settings and restore…?') |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_devreboot`


**Endpoints**

- [`POST /1/Device/CM/Reboot`](fizz-modem-api.md#ep-post-1-device-cm-reboot) — REBOOT the gateway
- [`POST /1/Device/CM/Reboot`](fizz-modem-api.md#ep-post-1-device-cm-reboot) — FACTORY RESET the gateway (wipes all settings, then reboots)

<a id="page-admin_ippass"></a>
## Admin > IP Passthrough — `admin_ippass`

**Title:** Setting IP Passthrough  
**Description:** Subtitle: "You can set IP Passthrough here." Passes the public WAN IP through to selected LAN ports (port mode) or to up to 10 MAC addresses (MAC mode) while the gateway stays in router mode.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| IP Passthrough Enable | button group ON/OFF (#adminIPPassEnable, the button name attribute carries the value) | ON \| OFF | `ippassEnable` | OFF hides all other rows |
| IP Passthrough Mode | button group Port/MAC (#adminIPPassMode) | port \| mac | `ippassMode` | Forced to 'port' and the MAC button hidden when wanMode=='ether_wan_mode' |
| IP Passthrough Port | toggle buttons 1,2,3,4 (#adminIPPassPort) | 'p1;p2;p3;p4', each '0' or '1' (index = LAN port-1) | `ippassPort` | Port 4 is shown only when wanMode=='docsis_mode'. On CODA-5519 there are 3 ports and port 3 is hidden in ether WAN mode. If the stored string has fewer than 3 parts, a toggle resets it to '0;0;0;0'. |
| IP Passthrough MAC | list of MAC chips with '-' buttons, plus a text input (placeholder 'Enter the MAC address') and a '+' button | ';'-separated uppercase MACs, maximum 10 | `ippassMac` | Each MAC must match XX:XX:XX:XX:XX:XX hex and must not be all zeros or all FF ($.hitron.checkMacAddress). Duplicates are rejected. Hard-coded error texts: 'The MAC address is wrong.', 'The max number of MAC addresses is 10.', 'The MAC address already exists in the list.' |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_ippass`


**Endpoints**

- [`GET /1/Device/IpPass`](fizz-modem-api.md#ep-get-1-device-ippass) — Read the IP passthrough config
- [`POST(_method=PUT) /1/Device/IpPass`](fizz-modem-api.md#ep-post-1-device-ippass) — Save the IP passthrough config

<a id="page-security_firewall"></a>
## Security > Firewall — `security_firewall`

**Title:** Firewall Settings  
**Description:** Subtitle: "Protect your network from unauthorized access by using…." (removed on Chita). Choose the firewall level (Maximum/Typical/Minimum/Custom) with per-service Allow/Deny in Custom mode, and Ping From WAN. IPv4/IPv6 tabs appear only when the GET returns more than one entry. Rogers builds (isCodaRog) also show Firewall Status (fw_status) and hide the levels when the firewall is disabled. Each level shows a descriptive block, for example Maximum: "Allow (LAN-To-WAN): HTTP and HTTPS (TCP port 80, 443); DNS (TCP/UDP port 53); NNTP and NTP(TCP port 119,UDP port 123); email (TCP port 25, 110, 143, 465, 587, 993, 995); VPN(GRE, UDP 500, TCP 1723); iTunes (TCP port 3689); IKEv2 tunnels (UDP port 4500). Blocked: All unrelated LAN to WAN traffic and enable IDS." Typical: "Allow All; Blocked: IDS enabled, IDENT (port 113); Peer-to-peer apps: kazaa (TCP/UDP 1214), bittorrent (TCP 6881-6999), gnutella (TCP/UDP 6346), vuze (TCP 49152-65534)". Minimum: "Allow All; Blocked: IDS enabled, IDENT (port 113)". Custom: "Blocked: No access to local network from Internet. Limited: Commonly used services as given below can be blocked ...".

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| IPv4 / IPv6 tabs | nav tabs (.modeSelect) | IPv4 \| IPv6 | `mode` | Shown only if the GET returns more than one element |
| Firewall Status (Rogers only) | label | Enable -> 'in service', else 'Down' | `fw_status` |  |
| Firewall Level | button group | Maximum \| Typical \| Minimum \| Custom | `securityLevel` |  |
| Entire Firewall (Custom only) | button group ON/OFF | ON \| OFF | `customFirewall` | Choosing OFF asks confirm('Warning:Disable firewall will leave your network in danger! Are you sure?') and forces extPingEnable='Allow' on all entries |
| HTTP (Custom, firewall ON) | button group Allow/Deny | Allow \| Deny | `customHttp` |  |
| ICMP (Custom, firewall ON) | button group Allow/Deny | Allow \| Deny | `customIcmp` |  |
| P2P (Custom, firewall ON) | button group Allow/Deny | Allow \| Deny | `customP2P` |  |
| Ident (Custom, firewall ON) | button group Allow/Deny | Allow \| Deny | `customIdent` |  |
| Ping From WAN | button group Allow/Deny | Allow \| Deny | `extPingEnable` | Applied to every entry (IPv4 and IPv6) in the collection |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_firewall`


**Endpoints**

- [`GET /1/Device/Firewall/Level`](fizz-modem-api.md#ep-get-1-device-firewall-level) — Read the firewall level settings (one object per IP mode)
- [`POST(_method=PUT) /1/Device/Firewall/Level`](fizz-modem-api.md#ep-post-1-device-firewall-level) — Save the firewall level

<a id="page-security_inbound"></a>
## Security > IPv6 Inbound — `security_inbound`

**Title:** IPv6 Inbound Firewall  
**Description:** Global IPv6 firewall enable and IPv6 'Ping on WAN Interface', plus the 'IPv6 Inbound Firewall Rules' table (Application Name, Port Range, Protocol, Local IP/CIDR, Remote IP/CIDR, Status, Manage, Remove). Rules are edited in the #RulesModal dialog 'Add a rule for IPv6 Inbound Firewall'. Save sends the global flags and the complete rule list in one request. The client allows at most 256 rules ('The rule list has reached the max number.').

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Firewall | button group Enabled/Disabled | ON \| OFF | `IPv6FirewallOnOff` |  |
| Ping on WAN Interface | button group Allow/Deny | ON (Allow) \| OFF (Deny) | `IPv6PingOnOff` |  |
| Common Application (modal) | select #appNameSel | -SERVICES-(custom); AIM TCP 5190; BGP TCP 179; BOOTP-CLIENT UDP 68; BOOTP-SERVER UDP 67-68; CU-SEEME BOTH 7648; DNS BOTH 53; FINGER TCP 79; FTP TCP 20-21; H323 TCP 1720; HTTP TCP 80; HTTPS TCP 443; ICQ TCP 5190; IRC BOTH 6660-6669; NEWS TCP 144; NFS UDP 2049; NNTP TCP 119; POP3 TCP 110; PPTP TCP 1723; RCMD TCP 512; REAL-AUDIO TCP 7070; REXEC TCP 514; RLOGIN TCP 513; RTELNET TCP 107; RTSP BOTH 554; SFTP TCP 115; SMTP TCP 25; SNMP BOTH 161; SNMP-TRAPS BOTH 162; SQL-NET TCP 1521; SSH BOTH 22; STRMWORKS UDP 1558; TACACS UDP 49; TELNET TCP 23; TFTP UDP 69; VDOLIVE TCP 7000 | `appName/protocol/portStart/portEnd presets` | Picking a preset sets appName to the preset name and locks the name, protocol and port inputs |
| Application Name | text #appName maxlength=15 |  | `appName` | Required. Must match /^[a-zA-Z0-9-_]{1,64}$/ ($.hitron.checkServiceName). Errors 'Application name cannot be null.' and 'Invalid Character in Application Name.' |
| Protocol | select #protocol | UDP \| TCP \| BOTH (label TCP/UDP) | `protocol` |  |
| Port Range | text #portStart ~ #portEnd, maxlength 5 each |  | `portStart / portEnd` | $.hitron.checkPort (integer 1-65535). Start must be <= end. Both are required ('The port number cannot be 0 or null.'). The overlap check is commented out. |
| Local IP/CIDR | button group Any/Specific + text #localIp maxlength=50 | Any \| Specific | `localOnOff / localIp` | $.hitron.checkIpv6Address(v, true): IPv6 with optional /prefix 20-128. It rejects ::, ::1, ::ffff:.../96 and fe8x link-local addresses. The prefix is normalized with parseInt. The value must not equal IPv6LanIp ('Local IP is same with LAN IP.'). Any clears localIp. Specific with an empty IP gives 'IP address cannot be null.' |
| Remote IP/CIDR | button group Any/Specific + text #remoteIp maxlength=50 | Any \| Specific | `remoteOnOff / remoteIp` | Same IPv6 validation as Local IP |
| Rule Status | button group ON/OFF (modal name modalruleOnOff; table row name ruleOnOff) | ON \| OFF | `ruleOnOff` |  |
| Add Rule / Manage / Remove | buttons |  |  | Remove is client-side (model.destroy) until Save |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_inbound`


**Endpoints**

- [`GET /1/Device/Firewall/Inbound/Status`](fizz-modem-api.md#ep-get-1-device-firewall-inbound-status) — Read the IPv6 firewall global flags
- [`GET /1/Device/Firewall/Inbound/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-inbound-rules) — Read the IPv6 inbound allow rules
- [`POST(_method=PUT) /1/Device/Firewall/Inbound`](fizz-modem-api.md#ep-post-1-device-firewall-inbound) — Save the IPv6 firewall flags and the full rule list in one request

<a id="page-security_servicefilter"></a>
## Security > Port Blocking — `security_servicefilter`

**Title:** Port Blocking  
**Description:** "Port blocking is used to block certain outbound…." Managed Services table: a Filter Enabled toggle plus rules with Application Name, Protocol, Port Range, Managed Weekdays, Managed Time, Status, Manage and Remove. A Trusted PC List table holds hosts exempt from the rules (Application Name/Host Name, IP Address, Status). Edits happen in modals #CpeModal ('Manage Device') and #TrustModal ('Trust Manage Device'). Save All sends one request. In the GUI this was formerly called 'Service Filter'; the Status > Overview page reads the same GET endpoints.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Filter Enabled | button group Enabled/Disabled | ON \| OFF | `allRulesOnOff (sent as 'enable')` |  |
| Application Name (rule modal) | text maxlength=64 |  | `appName` | Required. Must match /^[a-zA-Z0-9-_]{1,64}$/. Must be unique (case-insensitive). Errors 'Application name cannot be null.', 'Invalid Character in Application Name.' and 'Repeated application name is invalid.' |
| Protocol | select #protocol | 1=TCP \| 2=UDP \| 3=TCP/UDP | `protocol` |  |
| Port Range | text #port_start ~ #port_end |  | `port_start / port_end` | Integers 1-65535 with no leading zeros or decimals. Start must be <= end. The range must not overlap any other rule regardless of protocol ('Port range over lap.'). Both are required. |
| Rule Status | button group Enabled/Disabled | Enabled \| Disabled | `managed` | A NEW rule is added to the list only if managed=='Enabled' |
| Manage All Day | button group YES/NO | YES \| NO | `blockAllTime` | YES resets blockedWeekdays='1111111' and the time to 00:00-23:59 |
| Managed Weekdays | 7 toggle buttons Sun..Sat (red = blocked) | 7-char string, index 0=Sun..6=Sat, '1'=blocked, '0'=not | `blockedWeekdays` | '0000000' is rejected ('Managed weekdays cannot be null.') |
| Manage Time Start (From hh:mm To hh:mm) | 4 text inputs maxlength=2 |  | `tacStartHour, tacStartMin, tacEndHour, tacEndMin` | Hours 0-23, minutes 0-59, start <= end ('Invalid time format.'). Values are stored as typed (e.g. '00'). |
| Host Name (trusted modal) | text maxlength=64 |  | `hostname` | Required. Must match /^[a-zA-Z0-9-_]{1,64}$/ and be unique (case-insensitive). Errors 'Invalid host name.', 'Repeated Host name is invalid.' and 'Host name cannot be null.' |
| IP Address (trusted modal) | text |  | `trustIp` | IPv4 per checkIpInput. Must differ from privateLanIp ('Device IP is same with LAN IP.'). Must lie in the LAN subnet given by privateLanIp/subMask ('Host IP address isn't in LAN IP address subnet.'). Must be unique ('Repeated IP address is invalid.'). |
| Rule Status (trusted) | button group Enabled/Disabled | Enabled \| Disabled | `btnStatus` |  |
| Add Managed Service / Add Trusted Device | buttons |  |  | Blocked when the list length is greater than 20, so the effective maximum is 21 each ('The rule list has reached the max number.') |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_servicefilter`


**Endpoints**

- [`GET /1/Device/Firewall/ServiceFilter/Status`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-status) — Read the port-blocking master switch and the LAN subnet
- [`GET /1/Device/Firewall/ServiceFilter/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-rules) — Read the port-blocking rules
- [`GET /1/Device/Firewall/ServiceFilter/TrustRules`](fizz-modem-api.md#ep-get-1-device-firewall-servicefilter-trustrules) — Read the trusted (exempt) PCs
- [`POST(_method=PUT) /1/Device/Firewall/ServiceFilter`](fizz-modem-api.md#ep-post-1-device-firewall-servicefilter) — Save the switch, rules and trusted list in one request

<a id="page-security_macfilter"></a>
## Security > Device Filter — `security_macfilter`

**Title:** Device Filter  
**Description:** Subtitle: "You can block/allow the network access for specified devices here" (removed on Chita). The Connected Devices table (paged 10 per page with << < > >>) is loaded on demand with Show/Refresh, and each row has a Manage button. The Managed Devices table has a Block Rules selector (Allow All / Allow Listed / Block Listed) and rules with Host Name, MAC Address, Managed Weekdays, Managed Time and Manage. Edits happen in the #CpeModal 'Manage Device' dialog. Setting 'Device Managed'=NO and clicking Apply removes the entry. Save sends the type and the full list in one request.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Connected Devices (Show/Refresh) | button #btnShowConnectedDevice + table + pager #CDMTop/#CDMLast/#CDMNext/#CDMEnd |  |  | Columns: Host Name=unescape(hostName), IP Address=ip, MAC Address=macAddr (upper-cased), Type=addressSource, Interface=connectType, Status=status ('1' is Active, otherwise Inactive), Action=Manage. The pager appears when hostNum > 10. |
| Block Rules | button group | Allow All \| Allow Listed \| Block Listed | `blockType (sent as 'Type')` | 'Allow Listed' is refused while the managed list is empty ('Please add a device to the managed list first.') |
| Host Name (modal) | text maxlength=64 (disabled for devices picked from Connected Devices) |  | `hostName` | Lower-cased, must match the printable-char regex of $.hitron.checkServiceNameWithSpecial ({1,64}), and must be unique. It is then stored JS-escape()d. Errors 'Invalid host name.', 'Repeated Host name is invalid.' and 'Host name cannot be null.' For a connected device whose name is already managed, '_<MAC>' is appended. |
| MAC Address (modal) | text placeholder 00:00:00:00:00:00 (disabled for connected devices) |  | `macAddr` | Upper-cased. Must be XX:XX:XX:XX:XX:XX, not all zeros or all FF, and unique. Errors 'Invalid MAC address.' and 'Repeated MAC Address is invalid.' |
| Device Managed | button group YES/NO | YES \| NO | `managed` | NO plus Apply destroys the model, removing it from the list |
| Manage All Day | button group YES/NO | YES \| NO | `blockAllTime` | YES resets the weekdays to '1111111' and the time to 00:00-23:59 |
| Managed Weekdays | 7 toggle buttons Sun..Sat | 7-char string Sun..Sat, '1'=managed (red) | `blockedWeekdays` | '0000000' is rejected on Apply |
| Manage Time Start (From hh:mm To hh:mm) | 4 text inputs maxlength=2 |  | `tacStartHour, tacStartMin, tacEndHour, tacEndMin` | Hours 0-23, minutes 0-59, start <= end |
| Add Managed Device | button #btnAddDevice |  |  | Also auto-loads Connected Devices. Refused when the list length is greater than 20. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_macfilter`


**Endpoints**

- [`GET /1/Device/Firewall/DeviceFilter/Type`](fizz-modem-api.md#ep-get-1-device-firewall-devicefilter-type) — Read the device-filter policy
- [`GET /1/Device/Firewall/DeviceFilter/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-devicefilter-rules) — Read the managed device list
- [`GET /1/Device/Hosts/{start}`](fizz-modem-api.md#ep-get-1-device-hosts-start) — Page through the connected LAN hosts (10 per page)
- [`POST(_method=PUT) /1/Device/Firewall/DeviceFilter`](fizz-modem-api.md#ep-post-1-device-firewall-devicefilter) — Save the device-filter policy and the full managed list

<a id="page-security_vpnpt"></a>
## Security > VPN Passthrough — `security_vpnpt`

**Title:** VPN Passthrough  
**Description:** Three Enabled/Disabled toggles for IPSec, PPTP and L2TP passthrough. The Help button is commented out in the HTML and the page has no #myModal, so there is no Help.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| IPSec Passthrough | button group Enabled/Disabled | ON \| OFF | `vpnIpsecOnOff` |  |
| PPTP Passthrough | button group Enabled/Disabled | ON \| OFF | `vpnPptpOnOff` |  |
| L2TP Passthrough | button group Enabled/Disabled | ON \| OFF | `vpnL2tpOnOff` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/Firewall/VPN`](fizz-modem-api.md#ep-get-1-device-firewall-vpn) — Read the VPN passthrough flags
- [`POST(_method=PUT) /1/Device/Firewall/VPN`](fizz-modem-api.md#ep-post-1-device-firewall-vpn) — Save the VPN passthrough flags

<a id="page-advanced_switch"></a>
## Advanced > Switch Setup — `advanced_switch`

**Title:** Switch Control  
**Description:** Subtitle: 'This page displays the speed/duplex/enable status of each switch port'. One row per LAN Ethernet port: Port ID with a Linked/Unlinked badge, Config (speed/duplex select), current Speed/Duplex, and Enable ON/OFF. Save posts the whole port array; the success message appears after a 2 s delay.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Port ID | text + badge | linked: 'Linked' or other (Unlinked) | `portId, linked` |  |
| Config | select per port | 0=Auto Negotiation, 1=2.5 Gbps Full Duplex (only if sup2500 is truthy), 2=1.0 Gbps Full Duplex, 3=100 Mbps Full Duplex, 4=100 Mbps Half Duplex, 5=10 Mbps Full Duplex, 6=10 Mbps Half Duplex | `portConf` | Disabled when power=='OFF'. |
| Speed/Duplex | read-only text | duplex 'Full' -> Full, otherwise Half; '--' when unlinked | `speed, duplex` |  |
| Enable | button group ON/OFF per port | ON \| OFF | `power` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_switch`


**Endpoints**

- [`GET /1/Device/Advanced/AdvancedSwitch`](fizz-modem-api.md#ep-get-1-device-advanced-advancedswitch) — Per-port switch status and configuration.
- [`POST(_method=PUT) /1/Device/Advanced/AdvancedSwitch`](fizz-modem-api.md#ep-post-1-device-advanced-advancedswitch) — Save the port speed/duplex and enable state for all ports.

<a id="page-basic_ddns"></a>
## Advanced > DDNS — `basic_ddns`

**Title:** DDNS Settings  
**Description:** Subtitle: 'Configure this page to enable the router to work… client'. Fields: DDNS on/off, provider, username and password (or Token for DuckDNS), host name, and force-update interval. After a save with DDNS ON, the page shows 'Your settings have been saved and will push to….' and polls /1/Device/DDNS/Status once, 30 s later. On page load with DDNS ON it checks the status right away. Status results: '0' -> 'Your DDNS settings are completed successfully.', '-1' -> 'Your DDNS settings were NOT successfully applied. Please verify….', '-2' -> 'Failed connect to DDNS server, please wait a moment and try again.'.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Enable DDNS | button group ON/OFF | ON \| OFF | `ddnsOnOff` | When OFF all other inputs are disabled. |
| Service Provider | select #serviceProvider | 1=dyndns@dyndns.org, 2=default@freedns.afraid.org, 3=default@zoneedit.com, (4=default@no-ip.com commented out), 5=default@easydns.com, 6=default@tzo.com, 7=dyndns@3322.org, 8=default@sitelutions.com, 9=default@dnsomatic.com, 10=ipv6tb@he.net, 11=default@dynsip.org, 12=default@dynu.com, 13=default@duckdns.org | `ddnsSrvProvider` | A stored value of '0' is changed to '1' at save when enabled. |
| Token | text input #token maxlength 63 |  | `ddnsToken` | Shown only for provider 13 (DuckDNS). Required. /^[\w-]+$/ and printable ASCII ('Token has Invalid Character.'). |
| Username | text input #username maxlength 63 |  | `ddnsUsername` | Not shown for provider 13. Required ('Username cannot be null.'). Allowed characters: letters, digits, _ - ! @ # $ % ^ & * ( ) + = ~ ` ('Username has invalid character.'). Stored with JS escape() and displayed with unescape(). |
| Password | password input #password maxlength 63 |  | `ddnsPassword` | Required. Printable ASCII 0x20-0x7E ('Password has Invalid Character.'). escape()-encoded. |
| Host Name | text input #ddnshostname maxlength 63 |  | `ddnsHostnames` | Required. /^([a-z0-9]+(-[a-z0-9]+)*\.)+[a-z]{2,}$/ (lowercase FQDN) ('Host Name is invalid.'). |
| Force Update Interval | select #ddnsUpdateInterval | 3600=1 Hour, 7200=2 Hours, 86400=1 Day, 172800=2 Days, 604800=1 week, 1209600=2 weeks, 2592000=1 month (seconds) | `ddnsUpdateInterval` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_ddns`


**Endpoints**

- [`GET /1/Device/DDNS`](fizz-modem-api.md#ep-get-1-device-ddns) — Read the DDNS client configuration.
- [`GET /1/Device/DDNS/Status`](fizz-modem-api.md#ep-get-1-device-ddns-status) — Result of the last DDNS update attempt.
- [`POST(_method=PUT) /1/Device/DDNS`](fizz-modem-api.md#ep-post-1-device-ddns) — Save the DDNS configuration. When ON the gateway pushes an update to the provider.

<a id="page-advanced_route"></a>
## Advanced > Static Route — `advanced_route`

**Title:** Static Route  
**Description:** Subtitle: 'You can add/edit/delete the static route settings… edit'. A table of up to 16 static routes: Name, Destination IP, Gateway IP Address, Active (ON/OFF, editable inline), Manage, Action (Remove). A hidden 'Send RIP' column holds RipOnOff. Add and Manage open a modal (Name, Destination IP, Gateway IP Address, Enable). Apply only updates the client list; the 'Save Changes' button posts the whole list. Destination IP has no mask field; Router_mask stays '' (the client default).

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Name | text input maxlength 20 |  | `Router_des` | checkServiceName /^[a-zA-Z0-9-_]{1,64}$/ ('Invalid name.'). Unique, case-insensitive ('Repeated name is Invalid.'). |
| Destination IP | text input |  | `Router_destIp` | checkIpInput 'StaticRoute': first octet 1-223, middle 0-255, last 0-254 ('Invalid IP address.'). |
| Gateway IP Address | text input |  | `Route_gateway` | checkIpInput: last octet 1-254. |
| Rip (hidden row/column) | button group ON/OFF | ON \| OFF (default OFF) | `RipOnOff` |  |
| Enable / Active | button group ON/OFF (modal and table row) | ON \| OFF (default ON) | `RuleOnOff` |  |
| (no UI) mask | none |  | `Router_mask` | Client default ''. Not editable. |
| Save Changes / Add / Help; Manage / Remove per row; Apply / Close in modal | buttons |  |  | Add is blocked at 16 routes ('The rule list has reached the max number.'). |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_route`


**Endpoints**

- [`GET /1/Device/Routing/staticRouter`](fizz-modem-api.md#ep-get-1-device-routing-staticrouter) — List the static routes.
- [`POST(_method=PUT) /1/Device/Routing/staticRouter`](fizz-modem-api.md#ep-post-1-device-routing-staticrouter) — Replace the whole static route table.
- [`POST(_method=DELETE) /1/Device/Routing/staticRouter`](fizz-modem-api.md#ep-post-1-device-routing-staticrouter) — Possible implicit per-route delete when Remove is clicked.

<a id="page-advanced_location"></a>
## Advanced > Device Location — `advanced_location`

**Title:** Device Location  
**Description:** Subtitle: 'Please set where your device locates here'. A single free-text 'Device Location' field (maxlength 255), meant to help mesh/extender optimisation. URL validation exists but is commented out, so no client validation applies.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Device Location | text input maxlength 255 |  | `locationText` | Committed to the model on blur, encoded with JS escape(). Displayed with unescape(). |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_location`


**Endpoints**

- [`GET /1/Device/Router/Location`](fizz-modem-api.md#ep-get-1-device-router-location) — Read the stored device location.
- [`POST(_method=PUT) /1/Device/Router/Location`](fizz-modem-api.md#ep-post-1-device-router-location) — Save the device location text.

<a id="page-status_docsis_wan"></a>
## Status > DOCSIS WAN (hidden on Fizz) — `status_docsis_wan` (hidden on Fizz)

**Title:** DOCSIS WAN - 'This menu displays both upstream and downstream signal parameters'  
**Description:** Cable-modem RF status: DOCSIS Overview (network access, CM IP/mask/gateway/lease); Downstream SC-QAM table with a 'Reset FEC Counters' button; OFDM Downstream table; Upstream SC-QAM table; OFDMA Upstream table. Rows are appended on each 'reset' event; the tbody is not cleared before render, except after a FEC reset. No Help button and no automatic polling.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| DOCSIS Overview: Network Access | text | e.g. Permitted / Denied | `ntAccess` |  |
| IP Address | text |  | `ip` | eval()'d array; 2 entries -> 'a,b' |
| Subnet Mask | text |  | `subMask` |  |
| Gateway IP Address | text |  | `gw` |  |
| DHCP Lease Time | text |  | `lease` |  |
| Downstream Overview: Port ID / Frequency (Hz) / Modulation / Signal strength (dBmV) / Channel ID / Signal noise ratio (dB) / Bytes / Correcteds / Uncorrectables | table |  | `portId, frequency, modulation, signalStrength, channelId, snr, dsoctets, correcteds, uncorrect` |  |
| Reset FEC Counters | button (#resetBtn) |  |  | POSTs resetval=1 on the first DS row, then re-fetches DsInfo |
| OFDM Downstream Overview: Receiver / FFT type / Subcarr 0 Frequency(MHz) / PLC locked / NCP locked / MDC1 locked / PLC Location / Occupied BW(MHz) / Subcarriers / PLC power(dBmv) | table |  | `receive, ffttype, Subcarr0freqFreq, plclock, ncplock, mdc1lock, plclocation, occupiedbw, datasubcarriers, plcpower` |  |
| Upstream Overview: Port ID / Frequency (Hz) / Modulation / Signal strength (dBmV) / Channel ID / Bandwidth | table |  | `portId, frequency, modulationType, signalStrength, channelId ('0' shown as '---'), bandwidth` |  |
| OFDMA Overview: Channel Index / State / lin Digital Att / Digital Att / BW (sc's*fft) / Report Power / Report Power1_6 / FFT Size | table |  | `uschindex, state, digAtten, digAttenBo, channelBw, repPower, repPower1_6, fftVal` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/CM/SysInfo`](fizz-modem-api.md#ep-get-1-device-cm-sysinfo) — DOCSIS overview (CM provisioning/IP)
- [`GET /1/Device/CM/DsInfo`](fizz-modem-api.md#ep-get-1-device-cm-dsinfo) — Downstream SC-QAM channels
- [`POST /1/Device/CM/DsInfo`](fizz-modem-api.md#ep-post-1-device-cm-dsinfo) — Reset downstream FEC (corrected/uncorrectable) counters
- [`GET /1/Device/CM/UsInfo`](fizz-modem-api.md#ep-get-1-device-cm-usinfo) — Upstream SC-QAM channels
- [`GET /1/Device/CM/DsOfdm`](fizz-modem-api.md#ep-get-1-device-cm-dsofdm) — DOCSIS 3.1 OFDM downstream
- [`GET /1/Device/CM/UsOfdm`](fizz-modem-api.md#ep-get-1-device-cm-usofdm) — DOCSIS 3.1 OFDMA upstream

<a id="page-status_moca"></a>
## Status > MoCA (hidden on Fizz) — `status_moca` (hidden on Fizz)

**Title:** MoCA Information - 'This menu displays general information of the device'  
**Description:** Read-only MoCA interface summary and MoCA node list. No Help button and no polling.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Firmware Version | text |  | `fwVersion` | Row hidden if empty |
| MAC Address | text |  | `mocaMac` |  |
| Coax TX | text |  | `coaxTx` | '<n> bytes' |
| Coax RX | text |  | `coaxRx` |  |
| Channel Plan | text | '0' MoCA Extended Band D; '1' MoCA Sub-Band D-low; '2' MoCA Sub-Band D-high; '5' Custom Band | `fs_mode` |  |
| Link Status | text |  | `mocaLink` |  |
| Network Security | text |  | `mocaNTSecurity` |  |
| Link Up Time | text |  | `mocaLinkuptime` | Seconds -> 'DDD day HHh:MMm:SSs'; '0' -> blank |
| Current Version | text |  | `mocaCurrentVersion` |  |
| MoCA Node List: Node ID / MoCA MAC / MoCA Version / Rx Power / Tx Rate / Rx Rate / Tx Packets / Rx Packets / Rx Packet Errors | table |  | `nodeID, moca_mac, moca_version, rxPower, txRate, rxRate, txPackets, rxPackets, rxpacketErrors` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/MoCA`](fizz-modem-api.md#ep-get-1-device-moca) — MoCA interface status (same URL as the Basic > MoCA settings model)
- [`GET /1/Device/MoCA/MocaNode`](fizz-modem-api.md#ep-get-1-device-moca-mocanode) — MoCA node table

<a id="page-advanced_docsis"></a>
## Advanced > Docsis (hidden on Fizz) — `advanced_docsis` (hidden on Fizz)

**Title:** Docsis - 'Toggle Mode between Docsis 3.0 and Docsis 3.1'  
**Description:** Switches the cable modem between DOCSIS 3.0 and DOCSIS 3.1 operation. Saving shows 'Your changes have been saved. modem will reboot, please wait...', which implies the modem reboots after the change.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Docsis Mode | toggle buttons | 'Disabled' = Docsis 3.0, 'Enabled' = Docsis 3.1 | `DocsisModeInfo` | Clicking the non-selected (btn-disabled) button sets the model value and the isEdit cookie |
| Save Changes | button #btnApply |  |  |  |
| Cancel | button #btnCancel |  |  | Re-fetches /data/getDocsis.asp |
| Help | modal #myModal |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_docsis`


**Endpoints**

- [`GET /data/getDocsis.asp`](fizz-modem-api.md#ep-get-data-getdocsis-asp) — Current DOCSIS mode
- [`POST /goform/Basic`](fizz-modem-api.md#ep-post-goform-basic) — Set DOCSIS mode (modem reboots)

<a id="page-advanced_spectrum"></a>
## Advanced > Spectrum (hidden on Fizz) — `advanced_spectrum` (hidden on Fizz)

**Title:** Spectrum  
**Description:** The template only contains an iframe (src='spectrum.html', class span12, height 450px). The original in-page ExtJS version is commented out. See pseudo-page 'spectrum' for what the iframe loads. The ExtJS app has three tabs: 'Scan', 'RealTime Monitor' and 'Constellation'. Dict strings imply Center/Span inputs and Power/Frequency/Time axes, plus Receiver Information, Modulation, Quadrature and In-phase. Validation strings: 'If Span is set to be 6MHZ, the valid….', 'Valid range of Center is 49 ~ 1048MHZ.', 'Valid range of Span is '. No Help modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Spectrum iframe | iframe |  |  | src=spectrum.html |
| Tabs: Scan / RealTime Monitor / Constellation | ExtJS tabpanel |  |  | xtypes scancharts, rtcharts, conspanel, defined in js/spectrum_app (not downloaded) |
| Center / Span | inputs (inferred from dict) | Center 49-1048 MHz (46-1051 MHz when Span=6 MHz); Span range message truncated in dict |  |  |

**Help:** _this page has no Help button._


<a id="page-advanced_speedtest"></a>
## Advanced > Speed Test (hidden on Fizz) — `advanced_speedtest` (hidden on Fizz)

**Title:** Speed Test - 'Test throughput'  
**Description:** Ookla-based WAN speed test. UI: 'Set Ookla Server' with buttons Auto / Self-assigned (no JS handlers bound to their ids), a hidden 'Ookla Server Address' row (#speedtestIsts), a 'Start Test' button, a Gauge area and a Result area. IMPORTANT: advanced_speedtest.html does NOT load js/advanced_speedtest.js. It loads js/KPIGauge/KPIGauge.js (not in the download); the include of js/speed_test.js is commented out. advanced_speedtest.js also references templates #speedtest-template and #speedResult-template that are missing from the HTML, so it would throw if loaded. The endpoints below come from advanced_speedtest.js and may be dead or differ from what KPIGauge.js does. Dict progress strings (probably used by KPIGauge.js): 'Testing', 'Test Finished', 'Preparing Upload Test', 'Preparing Download Test', 'Testing Upload Speed', 'Testing Download Speed', 'Server latency is', 'Download Speed', 'Upload Speed', 'ERROR: please check Ookla Server Address.', 'Error: Time out'.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Set Ookla Server | button group (#Auto 'Auto' selected, #Basic_Dmz_Self 'Self-assigned') |  |  | No handlers bound to these ids in the downloaded JS |
| Ookla Server Address | text #speedtestIsts (row hidden) |  | `speedtestIsts` | Domain name or IP per Help; default '' |
| Start Test | button #btnTest |  |  | data-loading-text 'Testing' |
| Help | modal #myModal |  |  |  |
| Gauge: | div #gauge / #testType |  |  |  |
| Result: | div #speedResultdiv |  | `speedResult` | '#' in the result string is replaced by <br> |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_speedtest`


**Endpoints**

- [`POST /goform/SpeedTest`](fizz-modem-api.md#ep-post-goform-speedtest) — Start a WAN speed test
- [`GET /data/getSpeedTestResult.asp`](fizz-modem-api.md#ep-get-data-getspeedtestresult-asp) — Poll speed-test progress/result

<a id="page-advanced_tr069"></a>
## Advanced > TR-069 (hidden on Fizz) — `advanced_tr069` (hidden on Fizz)

**Title:** TR-069 - 'You can configure your TR-069 settings here'  
**Description:** Shows and edits the TR-069 ACS URL.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| TR-069 URL | text input name=tr069Url |  | `tr069Url` | Validated on blur and on Save with the unanchored regex /https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{2,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)/. On blur failure: 'The value of TR-069 URL must be a valid URL' and Save is disabled. The Save-time check wrongly shows 'The value of RIP key ID must be in 0~2147483647.' (wrong dict key). |
| Save Changes | button #btnApply |  |  |  |
| Cancel | button #cancel |  |  | Re-fetches |
| Help | modal #myModal |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_tr069`


**Endpoints**

- [`GET /1/Device/Router/TR069`](fizz-modem-api.md#ep-get-1-device-router-tr069) — Read TR-069 settings
- [`POST(_method=PUT) /1/Device/Router/TR069`](fizz-modem-api.md#ep-post-1-device-router-tr069) — Save the TR-069 ACS URL

<a id="page-guest_login"></a>
## hidden - standalone captive-portal page for the Guest Wi-Fi SSID (guest_login.html) — `guest_login` (hidden on Fizz)

**Title:** Guest Login  
**Description:** Captive portal shown to guest-SSID clients. Password field (maxlength 32), a terms checkbox 'Agree the guest wifi terms and conditions.' that enables the 'Access Internet' button, and a 'Guest Wifi Terms and Conditions' modal filled from guest_terms.php. On success it redirects to '/' after 3 s. The language selector is commented out. No Help modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Password | password #user_password name=guest_password (maxlength 32) |  | `guest_password` | Enter key submits |
| Agree the guest wifi terms and conditions. | checkbox #guest_wifi_terms_check |  |  | The Access Internet button stays disabled until checked |
| Access Internet | button #btnLogin |  |  |  |
| Guest Wifi Terms and Conditions | modal #GuestWifiTermsTable |  |  | <pre> text from guest_terms.php |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /app/controllers/guest_terms.php`](fizz-modem-api.md#ep-get-app-controllers-guest-terms-php) — Guest Wi-Fi terms and conditions text
- [`GET /webpages/data/system_model.asp`](fizz-modem-api.md#ep-get-webpages-data-system-model-asp) — Model name for the document title
- [`POST /goform/GuestLogin`](fizz-modem-api.md#ep-post-goform-guestlogin) — Authenticate a guest Wi-Fi client to get Internet access

<a id="page-url_block"></a>
## hidden - standalone blocked-URL page (url_block.html), shown when parental control blocks a site — `url_block` (hidden on Fizz)

**Title:** Blocked Page  
**Description:** Page served in place of a blocked URL. In this firmware the password input, the explanatory paragraphs ('This page has been blocked based on your settings.' / 'Enter the parental control password to continue browsing this site') and the 'Access Blocked Page' button are all commented out. What remains is the 'Blocked Page' header, an English/Français dropdown (LANG_COOKIE) and the copyright. The JS still contains the override flow, but no visible element can trigger it. No Help modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Blocked Page (title) | heading |  |  |  |
| Language | dropdown .langSelect (en_US / fr_CA) |  |  | Cookie only |
| Parental Control Password | password #user_password (commented out) |  | `urlblock_password` |  |
| Access Blocked Page | button #btnLogin (commented out) |  |  |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /webpages/data/user_type.asp`](fizz-modem-api.md#ep-get-webpages-data-user-type-asp) — Whether parental-control password override is offered
- [`POST /goform/UrlBlock`](fizz-modem-api.md#ep-post-goform-urlblock) — Enter the parental-control password to get temporary (1 h) access to a blocked URL

<a id="page-spectrum"></a>
## hidden - iframe document used by Advanced > Spectrum (spectrum.html) — `spectrum` (hidden on Fizz)

**Title:** Spectrum analyser (ExtJS app)  
**Description:** Standalone document that loads jQuery, jquery.hitronext.js, lib/dict.js (English only, because lang_init is never called), ExtJS 4 (extjs4/ext-all.js + ext-all.css) and js/advanced_spectrum.js. That script starts Ext.application 'PM' with appFolder 'js/spectrum_app' and controller 'Spectrum', and renders a panel (min 660x450) with tabs Scan (xtype scancharts), RealTime Monitor (rtcharts) and Constellation (conspanel). Ext.Loader adds the cache-buster _dc. All data calls live in js/spectrum_app/** (not downloaded), so the spectrum data endpoints are unknown.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Scan | ExtJS tab (scancharts) |  |  | Center/Span inputs, Power vs Frequency chart (from dict) |
| RealTime Monitor | ExtJS tab (rtcharts) |  |  | Power vs Time (from dict) |
| Constellation | ExtJS tab (conspanel) |  |  | Receiver Information, Modulation, Quadrature / In-phase axes (from dict) |

**Help:** _this page has no Help button._


<a id="page-basic_dns"></a>
## hidden (alternate template for Basic > DNS) — `basic_dns` (hidden on Fizz)

**Title:** DNS Settings  
**Description:** An older variant of the DNS page. It uses the same endpoint as basic_landns but has no IPv6 controls: the IPv6 DNS inputs ipv6landns1/2 are inside if(0). In Manual mode (lanDnsOnOff=OFF) it shows DNS1/DNS2. In Auto mode it shows DNS Proxy Status and, when the proxy is ON, Domain Suffix and Proxy Hostname1/2. Switching to Auto restores the proxy value loaded from the server; switching to Manual sets dnsProxyOnOff=OFF.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| DNS Obtain | button group Auto / Manual | ON = Auto \| OFF = Manual | `lanDnsOnOff` |  |
| DNS1 / DNS2 | text inputs |  | `landns1, landns2` | checkIpInput. No repeats. At least one is required in Manual ('Please input the DNS information !'). |
| (hidden, if(0)) IPv6 DNS1/DNS2 | text inputs |  | `ipv6landns1, ipv6landns2` |  |
| DNS Proxy Status | button group | ON \| OFF | `dnsProxyOnOff` |  |
| Domain Suffix | text input |  | `domainSuffix` | checkDomainName (empty is allowed only on CODA-5x builds). |
| Proxy Hostname1 / 2 | text inputs |  | `proxyName1, proxyName2` | [A-Za-z0-9_]{1,127}, unique. |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_dns`


**Endpoints**

- [`GET /1/Device/DNS`](fizz-modem-api.md#ep-get-1-device-dns) — Read the DNS settings.
- [`POST(_method=PUT) /1/Device/DNS`](fizz-modem-api.md#ep-post-1-device-dns) — Save the DNS settings.

<a id="page-basic_moca"></a>
## hidden (Basic > MoCA) — `basic_moca` (hidden on Fizz)

**Title:** Coax (menu label: MoCA)  
**Description:** MoCA (coax networking) settings. Enable MoCA is always shown. When MoCA is ON, the remaining controls depend on UserType from /1/Device/Users/Type. UserType '2': Channel Plan, Security Mode, Password. UserType '1': Channel Plan, TxPower, BeaconPwrLevel, Security Mode, Password, NC Type. Channel and scan-range selects (fs_channel, fs_scan_start, fs_scan_end) are inside if(0) and never shown.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Enable MoCA | button group Enabled/Disabled | ON \| OFF | `moca_status` |  |
| Channel Plan | select #fs_mode | 0 = MoCA Extended Band D, 1 = MoCA Sub-Band D-low, 2 = MoCA Sub-Band D-high | `fs_mode` |  |
| TxPower | select #txpower | 0..12 (every integer; help says 3 dB steps) | `txpower` | UserType '1' only. |
| BeaconPwrLevel | select #beaconpwr | 0..15 (every integer; help says 0,3,6,9,12,15) | `beaconpwr` | UserType '1' only. |
| Security Mode | select #mocaNTSecurity | ON (Enabled) \| OFF (Disabled) | `mocaNTSecurity` |  |
| Password | text input #password maxlength 17 |  | `password` | 12-17 digits only ('The length of MoCA password should be 12 to 17.', 'The value of MoCA password should be consisted of 0-9.'). Disabled when security is OFF. Checked at Save when MoCA and security are both ON. |
| NC Type | button group Auto Negotiated / Preferred | 'Auto Negotiated' \| 'Preferred' | `nctype` | UserType '1' only. |
| (never rendered) Channel / Scan Range(start) / Scan Range(end) | selects | MHz values 875-1625; 0=SCAN | `fs_channel, fs_scan_start, fs_scan_end` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_moca`


**Endpoints**

- [`GET /1/Device/Users/Type`](fizz-modem-api.md#ep-get-1-device-users-type) — Account type, which decides which MoCA controls are shown.
- [`GET /1/Device/MoCA`](fizz-modem-api.md#ep-get-1-device-moca) — Read the MoCA configuration.
- [`POST(_method=PUT) /1/Device/MoCA`](fizz-modem-api.md#ep-post-1-device-moca) — Save the MoCA configuration.

<a id="page-basic_wan"></a>
## hidden (Basic > WAN Setup) — `basic_wan` (hidden on Fizz)

**Title:** WAN Information (menu label: WAN Setup)  
**Description:** Shows the WAN IPv4 and IPv6 settings and lets the user switch the IPv4 WAN from DHCP to static: WAN IP, mask, gateway, primary and secondary DNS. All IPv6 fields are read-only. Saving reboots the CM ('Saving changes to CM, and CM will reboot...'). Everything is disabled when WanIp is empty.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Assign WAN IP Automatically(DHCP) | button group Enabled/Disabled | ON \| OFF | `WanDHCPOnOff` | Disabled if WanIp==''. |
| WAN IP Address | text input #WanIp |  | `WanIp` | Editable only when DHCP is OFF. checkWANIpInput (a '/prefix' suffix is tolerated). Must be in the same subnet as WanGw. Reserved prefixes 192.168.254/100/220/106.x are rejected. Must not overlap the LAN, CM or other-LAN subnets ('WAN IP cannot be in the same subnet with….'). |
| Subnet Mask | text input #WanSubmask |  | `WanSubmask` | checkMaskInput. |
| Gateway IP Address | text input #WanGw |  | `WanGw` | checkIpInput. Must be in the same subnet as the WAN IP ('WAN IP and gateway aren't in same subnet.'). |
| Primary DNS Server / Secondary DNS Server | text inputs #PriDNS / #SecDNS |  | `PriDNS, SecDNS` | 'none' or empty is stored as ''. At least one is required when DHCP is OFF ('Please input the DNS information !'). |
| WAN IPv6 Address / prefix | disabled text + disabled select 0-128 |  | `Wan6Ip, Wan6Submask` |  |
| Gateway IPv6 Address | disabled text |  | `Wan6Gw` |  |
| Primary DNS Server (IPv6) | disabled text |  | `Wan6DNS` |  |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help basic_wan`


**Endpoints**

- [`GET /1/Device/WAN`](fizz-modem-api.md#ep-get-1-device-wan) — Read the WAN IPv4 and IPv6 configuration.
- [`GET /1/Device/DHCP/Lan`](fizz-modem-api.md#ep-get-1-device-dhcp-lan) — Get the LAN, CM and other-LAN subnets for the WAN conflict check.
- [`POST(_method=PUT) /1/Device/WAN`](fizz-modem-api.md#ep-post-1-device-wan) — Save the WAN IPv4 configuration (static or DHCP). The CM reboots.

<a id="page-advanced_rip"></a>
## hidden (Advanced > RIP Control) — `advanced_rip` (hidden on Fizz)

**Title:** RIP Control  
**Description:** Subtitle: 'You can configure your RIP settings here'. Configures RIP per interface (CPE or Cable). Global settings (enableAll, ripInterval, ripMetric) are written to both interface entries. The interface select switches which entry is edited and marks it enable='true' and the other 'false'. Auth controls are hidden on Rogers builds. Save posts both entries. Possible client bug: the reset event renders with interface=-1 before the success callback picks the active interface, which may throw on first load.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| RIP Control | button group Enabled/Disabled | 'true' \| 'false' | `enableAll` | Written to all entries. |
| Interface Name | select #ripInterface | 1 = CPE, 0 = Cable | `ripInterface (selects the entry; sets enable)` |  |
| RIP Send Version | select | 0=Do Not Send, 1=RIP1, 2=RIP2, 3=RIP1/2 | `ripSendType` |  |
| RIP Receive Version | select | 0=Do Not Receive, 1=RIP1, 2=RIP2, 3=RIP1/2 | `ripRecType` |  |
| Update Interval (Seconds) | text input |  | `ripInterval` | Digits only, 5-65535 ('The value of RIP update interval must be in 5~65535.'). Stored as a number. Written to all entries. |
| Default Metric | select | 1..15 | `ripMetric` | Written to all entries. |
| Authentication Type | select | 0=No Authentication, 1=Simple Password, 2=MD5 | `ripAuthType` | Hidden on Rogers builds. |
| Authentication Key & ID: Key | text input |  | `ripKey` | maxlength 16 (Simple) or 64 (MD5). Disabled for 0. Must not contain ` or \ ('Password has Invalid Character.'). Stored escape()-encoded. |
| Authentication Key & ID: ID | text input #ripKeyID |  | `ripKeyID` | Digits, 0-2147483647 ('The value of RIP key ID must be in 0~2147483647.'). Stored as a number. |
| Neighbour | disabled text input |  | `ripNeighborD` | Read-only display. |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help advanced_rip`


**Endpoints**

- [`GET /1/Device/Routing`](fizz-modem-api.md#ep-get-1-device-routing) — Read the RIP configuration per interface.
- [`POST(_method=PUT) /1/Device/Routing`](fizz-modem-api.md#ep-post-1-device-routing) — Save the RIP configuration for both interfaces.

<a id="page-wireless_atf"></a>
## hidden (intended: Wireless > ATF) — `wireless_atf` (hidden on Fizz)

**Title:** Air Time Fairness  
**Description:** Per-band Airtime Fairness. Shows 'ATF Enable' (Enabled/Disabled) for the active band; band tabs (2.4G/5G) appear only when the ATF SSID list contains both bands. When wifiChip=='mtlk' an 'SSID-based Airtime Allocation' row opens the #AtfSSID modal to set per-SSID airtime percentages (presets Primary-First / Equal / Custom). The modal's Apply only validates and commits locally; 'Save Changes' posts radio ATF objects (always) plus all SSID percentage objects (if changed) as one array. ATF Policy row is dead code (if(0)). MeshEnable=='1' disables everything.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Band tabs 2.4G / 5G | nav tabs |  |  | Only if ATFSSID list has entries for both bands. |
| ATF Enable | Enabled/Disabled buttons | Enabled \| Disabled | `atfEnable (ATF radio object of active band)` |  |
| ATF Policy (dead, if(0)) | Strict/Fair buttons | Restrict \| Fair | `atfPolicy` |  |
| SSID-based Airtime Allocation | button 'Configuration' -> modal |  |  | Only when wifiChip=='mtlk' (global from /1/Device/CM/Version). |
| Configuration preset (modal) | Primary-First / Equal / Custom buttons |  |  | Client-only presets on the active band's SSIDs in list order: Primary-First = 70,10,10,10 (qca, or mtlk with backhaulEnable=='0') or 70,5,5,10,10 (mtlk with backhaulEnable=='1'); Equal = 25 each (or 20 each with backhaul); Custom enables the inputs. Preset detected from current values when opening. |
| SSID Name / Airtime % (modal rows) | label + text maxlength 3 | 5-100 | `ssid (display, URI-encoded) / ssidatf` | Each value must match /^(\d{1,2}\|100)$/ and be >= 5 ('Please enter the number correctly(5 - 100).'). Modal Apply requires the active band to sum to 100 ('The sum of the ATF in these SSID MUST equal to 100.'); Close reverts to last applied values. |
| Save Changes / Cancel / Help | buttons |  |  | Save on mtlk requires both bands' SSID sums == 100. |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help wireless_atf`


**Endpoints**

- [`GET /1/Device/WiFi/Radios/ATF`](fizz-modem-api.md#ep-get-1-device-wifi-radios-atf) — Per-radio ATF state.
- [`GET /1/Device/WiFi/Radios/ATFSSID`](fizz-modem-api.md#ep-get-1-device-wifi-radios-atfssid) — Per-SSID airtime percentages.
- [`POST(_method=PUT) /1/Device/WiFi/Radios/ATF`](fizz-modem-api.md#ep-post-1-device-wifi-radios-atf) — Save ATF enable state and SSID airtime allocation.

<a id="page-wireless_ipsetting"></a>
## hidden (intended: Wireless > IP Setting) — `wireless_ipsetting` (hidden on Fizz)

**Title:** Wireless Network DHCP Settings  
**Description:** Subtitle 'Configure wireless DHCP setting'. One accordion per secondary SSID LAN (entries from GET /1/Device/DHCP/WIFI, skipping id 1 = primary/main LAN), each with IP Address, Subnet Mask, DHCP Start IP, DHCP End IP. Accordion titles on CODA-4 models: id 1 'Primary SSID', id 2 'Secondary SSID', others 'Multiple SSID'. Save posts the whole list. Extensive client-side conflict checks against CM/WAN/public/LAN subnets read from GET /1/Device/DHCP/Lan.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| IP Address | text |  | `privateLanIp` | Not empty ('IP address cannot be null.'); checkIpInput: 4 dotted decimals, no leading zeros, octet1 1-223, octet4 1-254 ('Invalid IP address.'). Changing it rewrites the first 3 octets of dhcpStarIp/dhcpEndIp. Must not contain 192.168.254., 192.168.100., 192.168.220., 192.168.106., 192.168.103. ('The IP address are reserved, please check.'). |
| Subnet Mask | text |  | `subMask` | Not empty ('Subnet mask must be set.'), contiguous mask, not 0.0.0.0 ('Invalid subnet mask value. Please use appropriate subnet mask.'); IP must not be network/broadcast address of last octet (checkLanAndSub). |
| DHCP Start IP | text |  | `dhcpStarIp` | Same IP checks; range rules: start<=end ('Invalid DHCP IP range. Please check value.'), start!=gateway ('DHCP start IP conflicts with gateway.'), gateway not inside pool ('SSID VLAN IP address conflicts with DHCP pool.'), start inside subnet ('DHCP start IP isn't in LAN IP address subnet.'). |
| DHCP End IP | text |  | `dhcpEndIp` | end!=gateway ('DHCP end IP conflicts with gateway.'), inside subnet ('DHCP end IP isn't in LAN IP address subnet.'). |
| Save Changes / Cancel / Help | buttons |  |  |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help wireless_ipsetting`


**Endpoints**

- [`GET /1/Device/DHCP/WIFI`](fizz-modem-api.md#ep-get-1-device-dhcp-wifi) — Per-SSID LAN/DHCP settings.
- [`GET /1/Device/DHCP/Lan`](fizz-modem-api.md#ep-get-1-device-dhcp-lan) — Main LAN/WAN/CM addressing for conflict checks.
- [`POST(_method=PUT) /1/Device/DHCP/WIFI`](fizz-modem-api.md#ep-post-1-device-dhcp-wifi) — Save per-SSID LAN/DHCP settings.

<a id="page-mta_linestatus"></a>
## hidden (intended: MTA > Status) — `mta_linestatus` (hidden on Fizz)

**Title:** MTA (static heading); menu label 'Status'  
**Description:** Read-only eMTA provisioning and line status. Sections 'Startup Procedure' (Telephony DHCP, Telephony Security, Telephony TFTP, Telephony Registration Complete), 'Line Register Status' (Voice Line1/Line2) and 'Call Status' (Call Line1/Line2), rendered as coloured labels. The template contains a bug `if(voiceProtocol = "1")` (assignment) so the Line Register block is always shown and voiceProtocol is forced to '1' for the call-state rendering. The page JS never calls lang_load (static spans keep their inline text). No Help button.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Telephony DHCP | status label | Success \| Fail \| Process \| Error \| other -> [N/A] | `telDhcp` |  |
| Telephony Security | status label | BASIC \| HYBRID \| SECURE \| other -> [N/A] | `telSec` |  |
| Telephony TFTP | status label | Success \| Process \| other -> [N/A] | `telTftp` |  |
| Telephony Registration Complete | status label | Success \| Process \| other -> Fail | `telReg` |  |
| Voice Line1 / Voice Line2 (Line Register Status) | status label | Success \| Registering \| Fail \| Not Registered \| other -> Not configured | `Line1RegState / Line2RegState` |  |
| Call Line1 / Call Line2 (Call Status) | status label | Not Initialized \| Off-Hook(Talking) \| Off-Hook(RingBack) \| Off-Hook(Dial) \| Off-Hook \| On-Hook(Ringing) \| On-Hook \| On-Hook(Voice mail) (protocol 1 only) \| other -> Unknow | `line1CallState / line2CallState` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/MTA/StatusInfo`](fizz-modem-api.md#ep-get-1-device-mta-statusinfo) — eMTA provisioning and line/call status.

<a id="page-mta_dhcp"></a>
## hidden (intended: MTA > DHCP) — `mta_dhcp` (hidden on Fizz)

**Title:** Information related to the MTA DHCP.  
**Description:** Read-only MTA DHCP lease information: 'Network Address Information', 'Lease Parameters', 'PacketCable DHCP option 122'. Heading span id Mta_Dhcp_SubTitle is never localized because the page JS does not call lang_load (renders blank). No Help button.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| MTA MAC Address | text |  | `mtaMacAddr` |  |
| MTA IP Address | text |  | `mtaIpAddr` |  |
| FQDN | text |  | `mtaFQDN` |  |
| IP Address/Submask | text |  | `mtaIpAddr + '/' + mtaSubmask` |  |
| Gateway | text |  | `mtaGw` |  |
| Primary DNS | text |  | `mtaPriDns` |  |
| Secondary DNS | text |  | `mtaSecDns` |  |
| Lease Time | text |  | `mtaLeaseT` |  |
| SNMP Entity(Sub-option 3) | text |  | `mtaSnmp` |  |
| Kerberos Realm(Sub-option 6) | text |  | `mtaKr` |  |
| Provisioning Timer(Sub-option 8) | text |  | `mtaProvT` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/MTA/DhcpInfo`](fizz-modem-api.md#ep-get-1-device-mta-dhcpinfo) — MTA DHCP lease details.

<a id="page-mta_serviceflow"></a>
## hidden (intended: MTA > Service Flow) — `mta_serviceflow` (hidden on Fizz)

**Title:** Information related to the MTA Service Flow.  
**Description:** Two read-only tables: 'Service Flow' (provisioned, rows with flag==1) and 'Dynamic Service Flow' (flag==2). Columns: Index, SFID, Direction, Scheduling Type, Nominal Grant Interval, Unsolicited Grant Size, Tolerated Grant Jitter, Nominal Polling Interval, Minimum Reserved Packet Size, Maximum Traffic Rate, Minimum Reserved Rate, Maximum Traffic Burst. Two GETs are fired back-to-back on the same collection (URL swapped after the first fetch call); rows are routed by the 'flag' field. No Help button.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Index | table cell |  | `Index` |  |
| SFID | table cell |  | `SFID` |  |
| Direction | table cell |  | `Direction` |  |
| Scheduling Type | table cell |  | `ScheduleType` |  |
| Nominal Grant Interval | table cell |  | `NomGrantInterval` |  |
| Unsolicited Grant Size | table cell |  | `UnsolicitGrantSize` |  |
| Tolerated Grant Jitter | table cell |  | `TolGrantJitter` |  |
| Nominal Polling Interval | table cell |  | `NomPollInterval` |  |
| Minimum Reserved Packet Size | table cell |  | `MinReservedPkt` |  |
| Maximum Traffic Rate | table cell |  | `MaxTrafficRate` |  |
| Minimum Reserved Rate | table cell |  | `MinReservedRate` |  |
| Maximum Traffic Burst | table cell |  | `MaxTrafficBurst` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/MTA/ServiceFlow`](fizz-modem-api.md#ep-get-1-device-mta-serviceflow) — Provisioned voice service flows.
- [`GET /1/Device/MTA/DynamicServiceFlow`](fizz-modem-api.md#ep-get-1-device-mta-dynamicserviceflow) — Dynamic (call-time) voice service flows.

<a id="page-mta_calllog"></a>
## hidden (intended: MTA > Call Log) — `mta_calllog` (hidden on Fizz)

**Title:** This menu displays the eMTA log  
**Description:** Read-only call logs for two voice lines in one table: 'Line Table 1 Call Logs' and 'Line Table 2 Call Logs', columns Index and Description. Two GETs fired back-to-back (URL swapped between fetch calls); rows routed into tbody #callLog<lineNo>. No Help button, no clear action.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Index | table cell |  | `index` |  |
| Description | table cell |  | `description` |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/MTA/CallLog/{line}`](fizz-modem-api.md#ep-get-1-device-mta-calllog-line) — Call log of voice line {line}.

<a id="page-mta_diagnostics"></a>
## hidden (intended: MTA > Diagnostics) — `mta_diagnostics` (hidden on Fizz)

**Title:** Information related to the MTA Line Diagnostics.  
**Description:** Legacy line-diagnostics (GR-909 style) results page: Hazardous Potential, Foreign EMF, Resistive Faults, Receiver Off Hook, Ringer Equivalency (each a textarea), plus a 'Start' button whose label key Mta_LineDiagnostics_Start is missing from dict.js (renders 'Undefined') and which has NO click handler - no test can be started from this UI. Data comes from a legacy ASP path; collection declares postUrl but no save is ever called. Page JS does not call lang_load (heading keeps inline English text). No Help button.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Hazardous Potential | textarea (read-only in practice) |  | `HazardP` |  |
| Foreign EMF | textarea |  | `ForeignEMF` |  |
| Resistive Faults | textarea |  | `ResistiveF` |  |
| Receiver Off Hook | textarea |  | `RecOffHook` |  |
| Ringer Equivalency | textarea |  | `RingerE` |  |
| Start (label 'Undefined') | button |  |  | No handler bound. |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /data/mta_diagnostics.asp`](fizz-modem-api.md#ep-get-data-mta-diagnostics-asp) — Line diagnostics results.

<a id="page-admin_remote"></a>
## hidden (intended Admin > Remote Management) — `admin_remote` (hidden on Fizz)

**Title:** Remote Management  
**Description:** Subtitle: "You can enable/disable remote control protocols and ports here." Second section "Remote IP Range": "You can configure remote IP range list here." Controls WAN-side HTTP/HTTPS management (on/off and port) and the remote source-IP allow list. This page uses legacy /data/*.asp and /goform/* endpoints rather than the /1/Device REST API, so they may not exist on this firmware.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| HTTP - ON/OFF | button group | ON \| OFF | `HttpRuleOnOff` |  |
| HTTP - Port ID | text (disabled when OFF) |  | `HttpPort` | Integer 1-65535 with no leading zeros ($.hitron.checkInInput). Must differ from HttpsPort. Errors 'Http port error.' and 'Http Port Number cannot be equal to Https Port Number.' |
| HTTPS - ON/OFF | button group | ON \| OFF | `HttpsRuleOnOff` |  |
| HTTPS - Port ID | text (disabled when OFF) |  | `HttpsPort` | Integer 1-65535. Must differ from HttpPort. |
| Allow any host to access the device remotely | button group Enabled/Disabled | Enabled \| Disabled | `allowAll` | Enabled hides the IP range table and disables Add |
| IP Start / IP End (per row) | text inputs + Remove button |  | `ipStart / ipEndAddr` | IPv4 via $.hitron.checkIpInput (first octet 1-223, middle octets 0-255, last 1-254, no leading zeros). Start must be <= end, and ranges must not overlap (alerts 'Invalid remote IP range.' and 'IP address range is over lap, please check.') |
| Add range | text #ipstart, #ipend + button #btnAddList |  |  | Placeholder 'IP Address' |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help admin_remote`


**Endpoints**

- [`GET /data/getAdminAc.asp`](fizz-modem-api.md#ep-get-data-getadminac-asp) — Read the HTTP/HTTPS remote-access state and ports
- [`GET /data/getRemoteAllowAllStatus.asp`](fizz-modem-api.md#ep-get-data-getremoteallowallstatus-asp) — Read whether any remote host is allowed
- [`GET /data/getRemoteList.asp`](fizz-modem-api.md#ep-get-data-getremotelist-asp) — Read the remote IP allow ranges
- [`POST(_method=PUT) /goform/RemoteListCollection`](fizz-modem-api.md#ep-post-goform-remotelistcollection) — Save every changed part of the page in one batched request

<a id="page-admin_log"></a>
## hidden (intended Admin > Access Logs) — `admin_log` (hidden on Fizz)

**Title:** Access Logs  
**Description:** Subtitle: "All access Logs are displayed here". A table of web-UI logins with columns No., Access username, Access time, Access IP address and Access way, plus Refresh and Clear buttons. The page has no Help button or modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| No. | table cell |  | `index` |  |
| Access username | table cell |  | `username` |  |
| Access time | table cell |  | `time` |  |
| Access IP address | table cell |  | `ip` |  |
| Access way | table cell |  | `way` |  |
| Refresh / Clear | buttons #Button_Refresh / #Button_Clear |  |  |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/AccessLogs`](fizz-modem-api.md#ep-get-1-device-accesslogs) — Read the web access log
- [`POST(_method=PUT) /1/Device/AccessLogs`](fizz-modem-api.md#ep-post-1-device-accesslogs) — Clear the access log

<a id="page-security_vpn"></a>
## hidden (intended Security > VPN) — `security_vpn` (hidden on Fizz)

**Title:** VPN (Client)  
**Description:** VPN client configuration (PPTP or L2TP/IPSec) with a single 'Client' tab; the Server tab is commented out. It uses legacy RELATIVE URLs 'data/vpn.asp' and 'goform/Vpn', which resolve against /webpages/index.html to /webpages/data/vpn.asp and /webpages/goform/Vpn. These most likely do not exist on this firmware.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| VPN Connect Type | select #vpnconnecttype | 2=PPTP \| 1=L2TP/IPSec (0 = disabled, coerced to 2 on save) | `vpnconnecttype` |  |
| IPSec Enable (L2TP only) | button group Enabled/Disabled | Enabled \| Disabled | `ipsec` |  |
| Pre Key (L2TP only) | password #prekey maxlength=64 |  | `prekey` | When ipsec=Enabled it must pass $.hitron.checkSpecialChar: none of `~!@#$%^&*()_+=\|{}':;',[].<>/? and no spaces |
| VPN L2TP Server Address Type | select | 0=Server IP Address \| 1=Server Domain | `vpnL2tpAddrtype` |  |
| L2TP Server IP Address | text #l2tpaddr |  | `l2tpaddr` | checkIpInput when type 0 |
| L2TP Server Domain Name | text #l2tpdomain maxlength=256 |  | `l2tpdomain` | Must contain '.'; '\|', ';', '<' and '>' are rejected at positions > 0 |
| VPN PPTP Server Address Type | select | 0=IP \| 1=Domain | `vpnpptpAddrtype` |  |
| VPN PPTP Server IP Address | text #pptpaddr |  | `pptpaddr` |  |
| VPN PPTP Server IP Domain Name | text #pptpdomain maxlength=256 |  | `pptpdomain` |  |
| Username | text #vpnusername maxlength=64 |  | `vpnusername` | Non-empty and checkSpecialChar |
| Password | password #vpnpassword maxlength=128 |  | `vpnpassword` | Non-empty and checkSpecialChar |
| NAT Enable | button group Enabled/Disabled | Enabled \| Disabled | `lanif` |  |
| Interface (hidden row) | 3 toggle buttons SSID1/Ether, SSID2, SSID3 | 3-char bitmap, '1'=selected | `interface` |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_vpn`


**Endpoints**

- [`GET /webpages/data/vpn.asp`](fizz-modem-api.md#ep-get-webpages-data-vpn-asp) — Read the VPN client config
- [`POST /webpages/goform/Vpn`](fizz-modem-api.md#ep-post-webpages-goform-vpn) — Save the VPN client config

<a id="page-security_log"></a>
## hidden (intended Security > Logs) — `security_log` (hidden on Fizz)

**Title:** Firewall Logs  
**Description:** Subtitle: "All firewall events are displayed here" (removed on Chita). A table with No. and Event columns, plus Refresh and Clear buttons. The page has no Help button or modal.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| No. | table cell |  | `index` |  |
| Event | table cell |  | `event` |  |
| Refresh / Clear | buttons #Button_Refresh / #Button_Clear |  |  |  |

**Help:** _this page has no Help button._


**Endpoints**

- [`GET /1/Device/Firewall/Logs`](fizz-modem-api.md#ep-get-1-device-firewall-logs) — Read the firewall event log
- [`POST(_method=PUT) /1/Device/Firewall/Logs`](fizz-modem-api.md#ep-post-1-device-firewall-logs) — Clear the firewall log

<a id="page-security_keyword"></a>
## hidden (no template on this firmware; dict label Menu_Security_Kwd = 'Security > Keyword Filter') — `security_keyword` (hidden on Fizz)

**Title:** Keyword Filter  
**Description:** Pseudo-page: there is no security_keyword.html or .js in this firmware. The only references are commented-out read-only code in js/status_overview.js (lines 208-282) and a commented-out widget and templates in status_overview.html (lines ~71-99 and ~329-368). Dict strings that still exist: Security_Keyword_Filter_Subtitle = "You can configure which keyword and URL should be blocked here", Security_Keyword_Filter_Managed_Keyword_List = "Managed Keywords List", Security_Keyword_Filter_New_Keyword = "New Keyword", Security_Keyword_Filter_HostName = "Host Name", Security_Keyword_Filter_IPAddress = "IP Address", Security_Keyword_Filter_Empty = "Empty", plus Keyword_Filter, Keyword, Blocked_Time and Blocked_Weekdays.

**Fields**

| Label | Control | Options | API key | Notes |
|---|---|---|---|---|
| Keyword Filter (status) | label Active/Inactive (overview widget, commented out) | ON -> Active, else Inactive | `kwdfilter` |  |
| Keyword | table cell |  | `kwdName` |  |
| Blocked Time | table cell 'From hh:mm To hh:mm' |  | `tacStartHour, tacStartMin, tacEndHour, tacEndMin` |  |
| Blocked Weekdays | 7 indicator buttons Sun..Sat | '1'=blocked (red) | `blockedWeekdays` |  |
| Trusted PC List: Device Name / IP Address / Status | table | btnStatus Enabled\|Disabled | `hostname / trustIp / btnStatus` |  |

**Help:** this page has a Help dialog. Print it from your modem: `python fizz_modem_client.py help security_keyword`


**Endpoints**

- [`GET /1/Device/Firewall/KeywordFilter/Status`](fizz-modem-api.md#ep-get-1-device-firewall-keywordfilter-status) — Keyword filter master status
- [`GET /1/Device/Firewall/KeywordFilter/Rules`](fizz-modem-api.md#ep-get-1-device-firewall-keywordfilter-rules) — Keyword/URL block rules
- [`GET /1/Device/Firewall/KeywordFilter/TrustRules`](fizz-modem-api.md#ep-get-1-device-firewall-keywordfilter-trustrules) — Hosts exempt from keyword filtering
