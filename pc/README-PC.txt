CC User Web Link — send the clicked spot to the logging program
===============================================================

What it is for
--------------
In CC User Web, a click on the frequency of a spot tunes the TRX.
With CC User Web Link, the same click also sends to the logging program:
callsign, frequency, mode and locator of the DX.
The logging program (Swisslog, Log4OM, HRD Logbook, N1MM+, GridTracker…)
receives them as if they came from WSJT-X (UDP) and fills its QSO entry.
You only have to make the QSO and save it.

CQ and ITU: the WSJT-X format has no field for them. The logging program
computes them itself from the callsign (its country file).

1. Install Python (once)
------------------------
- Go to https://www.python.org/downloads/ and install the latest version.
- During the installation, tick « Add python.exe to PATH ».

2. Install CC User Web Link (once)
----------------------------------
- In CC User Web, LogLink tab, download ccuser-link.pyw
  (if the browser asks, choose « Keep »).
- Double-click ccuser-link.pyw: a small window opens,
  click « Install / update ».
- That's all: it runs in the background, WITHOUT a window, and starts by
  itself at each Windows log-on (shortcut in the Startup folder).
  No .bat file, no registry change.
  It is copied to %LOCALAPPDATA%\CCUserLink, without administrator rights.

3. Stop or remove
-----------------
- Double-click ccuser-link.pyw again: buttons « Stop »
  (until the next Windows log-on) and « Uninstall ».
- Settings: LogLink tab of the page (or %LOCALAPPDATA%\CCUserLink\ccuser-link.ini).
- Log (spots sent, errors): %LOCALAPPDATA%\CCUserLink\ccuser-link.log

4. The two ways the spot is passed on
-------------------------------------
- UDP in the WSJT-X format: Swisslog, Log4OM, GridTracker fill their QSO
  entry by themselves.
- Local mini DX cluster (telnet 127.0.0.1, port 7310): HRD, Logger32,
  SpotCollector (DXLab), DX4WIN, N1MM+, OpsLog… connect to it as to a real
  cluster; the clicked spot appears at the top of their cluster window,
  one click on it fills the entry.
- Everything is set in the LogLink tab of the page. The details for each
  logging program are in the page's help: Help > Version 3 Help, chapter 7.

5. Set up Swisslog
------------------
- Options | Digital Modes-Interface > WSJT-X / JTDX / MSHV / JS8Call UDP
  Settings: copy the IP address and Port of the « Main » line into
  « WSJT-X UDP to » of the LogLink tab, then click Apply.
  Do NOT use the port of the « Redirection » column.
- Swisslog's UDP button must be green.

6. Set up CC User Web
---------------------
- LogLink tab: tick « on a frequency click, send the spot … to the logging
  program », then click « Send a test spot ». The top bar must be green.
- The first time, Chrome may ask to access the apps on this device:
  answer « Allow ».
- In the DX list, click the FREQUENCY of the spot, not the callsign.

Good to know
------------
- The frequency: the logging program usually reads the frequency through
  its own CAT link with the TRX. A COM port can only be used by one program:
  if CC User Web holds the TRX port, the logging program cannot open it at
  the same time.
- Several logging programs or another port: LogLink tab, field
  « WSJT-X UDP to » (several targets possible, separated by commas).
