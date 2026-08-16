<div align="center">

<img src="screenshots/01-splash-dil-secimi.png" width="700" alt="Splash screen and language selection">

# Discord Message Cleaner

**Deletes only your own messages in a conversation you choose.**

English · Türkçe · Español · Deutsch

**English** · [Türkçe](README.tr.md)

[![Latest release](https://img.shields.io/github/v/release/tugayozayasan/discord-message-cleaner?label=latest%20release&color=E30A17)](../../releases/latest)
[![Downloads](https://img.shields.io/github/downloads/tugayozayasan/discord-message-cleaner/total?label=downloads&color=3BA55D)](../../releases)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4)
[![License](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

### ⬇️ [**Download DiscordMesajTemizleyici.exe**](https://github.com/tugayozayasan/discord-message-cleaner/raw/main/dist/DiscordMesajTemizleyici.exe)

<sub>Ready to run — no installation, no Python. Also available on the [Releases](../../releases/latest) page.</sub>

</div>

---

> [!CAUTION]
> ## ALL RESPONSIBILITY IS YOURS. DISCORD MAY BAN YOU.
>
> Discord's Terms of Service **explicitly prohibit** automating user accounts
> through the API (self-bots). Even though this only deletes messages you sent
> yourself, your account may be warned, restricted or permanently disabled.
>
> Deletion **cannot be undone.** Any data loss, account loss, financial or
> non-financial damage, and all legal liability arising from use of this software
> are entirely yours. The software is provided "as is", without warranty of any
> kind.
>
> On first launch the app shows this disclaimer in full and **will not let you
> accept it without scrolling to the end.**

## Why?

Discord gives you no way to bulk-delete your old messages in a conversation — you
have to remove them one by one, by hand. With hundreds of messages that takes
hours. This program does that job for you, slowly and under your control.

## Highlights

| | |
|---|---|
| 🛡️ **Dry run on by default** | Nothing is deleted on the first run; you only see what *would* be |
| 👤 **Only your own messages** | Never touches the other person's messages; skips undeletable system messages |
| 🐢 **2.4 s recommended delay** | Going lower raises the risk of being flagged as a bot — the app warns you via the (i) icon |
| ♻️ **Automatic retry** | On HTTP 429 (rate limit) it waits and resumes where it left off |
| 🌍 **4 languages** | Chosen at startup, switchable inside the app instantly |
| 🔒 **Nothing written to disk** | The token lives in memory only and is gone when you close the app |
| 🏠 **Server channels** | Your servers and their text channels are listed automatically — no hunting for channel IDs |
| 📅 **Date range** | Pick "everything before this date" in a separate window, without cluttering the screen |
| 📊 **Progress indicator** | A percentage when the target is known, a flowing bar when it isn't |
| 🧪 **Run test** | One click checks your connection, permissions and channel — deleting nothing |
| 🎯 **Filters** | Maximum deletion count and a text filter |
| ⏹️ **Stop any time** | The Stop button cuts the run cleanly |

## What it looks like

<div align="center">

### 1 · Startup — language selection
<img src="screenshots/01-splash-dil-secimi.png" width="680">

### 2 · Disclaimer
The checkbox and the **I accept** button stay locked until you scroll to the end
of the text.

<img src="screenshots/02-sorumluluk-reddi.png" width="620">

### 3 · Short usage guide
<img src="screenshots/03-nasil-kullanilir.png" width="620">

### 4 · Main window
<img src="screenshots/05-uygulama-en.png" width="680">

### 5 · Turkish
<img src="screenshots/04-uygulama-tr.png" width="680">

<table>
<tr>
<td width="52%" valign="top"><b>Token guide</b><br><br><img src="screenshots/06-token-rehberi.png"></td>
<td width="48%" valign="top"><b>Donate</b><br><br><img src="screenshots/07-bagis.png"></td>
</tr>
<tr>
<td valign="top"><b>Date range</b><br><br><img src="screenshots/08-tarih-araligi.png"></td>
<td valign="top"><b>System test</b><br><br><img src="screenshots/09-sistem-testi.png"></td>
</tr>
</table>

</div>

## Install

### Ready-to-run executable — recommended

Download [**`dist/DiscordMesajTemizleyici.exe`**](https://github.com/tugayozayasan/discord-message-cleaner/raw/main/dist/DiscordMesajTemizleyici.exe) and double-click it.
That is the whole process: no installation, no Python, a single file.

The same build is also attached to every entry on the
[Releases](../../releases/latest) page, together with the license and docs.

> **If Windows SmartScreen warns you:** that is expected, because the file is not
> signed with a code-signing certificate. **More info → Run anyway**. If you would
> rather not trust it, build it yourself from source (below).

### Run from source

```bash
git clone https://github.com/tugayozayasan/discord-message-cleaner.git
cd discord-message-cleaner
python cleaner.py
```

Python 3.10+ is enough. **No external dependencies** — standard library only
(`tkinter`, `urllib`).

### Build your own executable

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DiscordMesajTemizleyici --icon "assets/appicon.ico" --add-data "assets;assets" cleaner.py
```

## Usage

1. **Get your token.** The **? How to get a token** button in the app explains it
   step by step.
2. **Connect.** The badge in the top right turns green and your direct messages
   are listed. Use **↻** next to the list to refresh it.
3. **Pick a conversation.** Use the **Direct message / Server** switch on the
   Conversation card. Choosing Server lists your servers and their text channels
   automatically — you do not need to look up a channel ID.
4. **Optionally set a date range.** The **Choose date range** button on the
   Settings card opens a small window; pick two dates, a side left empty means no
   limit.
5. **Press Run test.** Your token, permissions, the selected channel and your
   delay setting are checked without deleting anything.
6. **Do a dry run first.** Nothing is deleted; the log shows exactly what would be.
7. If the list looks right, turn dry run off, press **Start** and confirm.

### Settings

| Setting | What it means |
|---|---|
| **Delay (sec)** | Pause between deletions. **Recommended: `2.4`.** Going below this noticeably increases the risk of Discord flagging you as a bot and banning your account. |
| **Max deletions** | `0` = unlimited. Try `10`–`20` on your first run. |
| **Text filter** | Empty = all messages. Otherwise only messages containing that text are deleted. |

## Security and privacy

- The token is **never written to disk**; it lives in memory only and is gone
  when you close the app.
- The program connects to Discord's own API and nowhere else. No data is sent
  anywhere.
- Your token is full access to your account: never share it, never post a
  screenshot of it.
- **Never paste code someone gives you into the browser Console.** That is
  exactly what Discord's warning there is about.
- The code is fully open — you can read what it does yourself. Five files, no
  external dependencies.
- The executable is **not code-signed**, which is why SmartScreen warns about it.
  If you would rather not trust it, build it from source.

### Virus scan

[**VirusTotal report**](https://www.virustotal.com/gui/file/05a3bb6c04c7e6ed1a8bcf785881aa0aa5105103eb0d1bbe3c283adc09111e05/details) — 2 of 67 engines flag the file.

Both are heuristic hits, not identifications of actual malware: Bkav Pro and
SentinelOne's static AI, the latter reporting it literally as *"Suspicious
Archive"*. The cause is PyInstaller: it bundles the Python interpreter and all
resources compressed inside a single executable, which unpacks itself to a temp
folder at runtime. That self-extracting pattern is also common in malware, so
some heuristic scanners flag it. Practically every PyInstaller build gets this.

The remaining 65 engines — Kaspersky, ESET, BitDefender, Microsoft, Avast,
Malwarebytes among them — report it clean. You do not have to take my word for
any of this: the source is right here, five files, no dependencies. Read it and
build it yourself.

## How it works

```
GET    /users/@me                        → your own user ID
GET    /users/@me/channels               → list of direct messages
GET    /channels/{id}/messages?limit=100 → page backwards through history
DELETE /channels/{id}/messages/{msg}     → only where author.id == your ID
```

Deletion runs on a separate thread so the interface never freezes. Progress is
passed to the UI through a queue. On HTTP 429 the program waits `retry_after`
seconds and tries again.

## Project layout

```
dist/          ready-to-run DiscordMesajTemizleyici.exe
cleaner.py     main app, Discord API, date/test/donate/token windows
onay.py        disclaimer + usage guide screen
splash.py      startup screen (language selection → loading)
tema.py        dark theme, buttons, switches, cards, date picker, tooltip
i18n.py        all strings for four languages
assets/        flag, Atatürk silhouette, signature and app icon (bundled into the exe)
screenshots/   README images
```

## FAQ

**Can I delete someone else's messages?**
No. The program only deletes messages whose `author.id` matches your account.

**Does it work in server channels?**
Yes. Switch to **Server** on the Conversation card and your servers and channels
are listed. You just need to be able to read that channel's history.

**Why does it ask for the token every time?**
Because nothing is written to disk. That is a deliberate choice.

**Can deleted messages be recovered?**
No. The operation cannot be undone — which is why dry run is on by default.

**What happens if I lower the delay to 0.3?**
It gets much faster, but your chance of tripping Discord's bot detection rises
sharply. The recommended value is 2.4 seconds.

## Support

If you find this useful you can support the project — the **♥ Donate** button in
the app offers two options:

- **Cash** → [ByNoGame](https://donate.bynogame.com/klevian)
- **Coin / USDT** → `0x413c2983959c53caa9ed07cae1e28f8da995257c` (BEP20 / BSC)

## License

[MIT](LICENSE) — use it, modify it, distribute it. The software is provided "as
is", without warranty of any kind.
