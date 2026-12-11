# Turkish Voice Mod v1.0 (DCS World)

## ⬇️ Download: [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

Latest release: **https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest** → `TurkceSesModu_v1.0.zip`

This mod replaces DCS World radio communications with Turkish. It covers the tower (ATC), the player's radio calls, wingman and flight members, AWACS, tanker, JTAC, ground crew and the F-16C voice warnings (Betty). An optional tool also translates the in-game radio menu (F1–F10) and the radio subtitles into Turkish.

> **This mod and its voices are free; they may not be used commercially, sold, or tied to donations or advertising revenue.**

> **Voice sources:**
> - **Player pilot:** source text-to-speech by **Microsoft Edge TTS** (`edge-tts`), voice conversion by **RVC** (Retrieval-based Voice Conversion, a model trained on the developer's own voice). The Turkish lines were read with edge-tts first, then converted to the developer's voice with RVC.
> - **Tower (ATC) and AWACS:** **Microsoft Edge TTS** (`edge-tts`; `tr-TR-AhmetNeural`, `tr-TR-EmelNeural`). No conversion.
> - **All other roles and Betty** (wingmen, flight members, tanker, JTAC, ground crew, F-16C voice warnings): **Coqui XTTS-v2** built-in speakers, `language="tr"`. **No real person's voice was cloned.** XTTS-v2 output is covered by the **Coqui Public Model License (CPML)**: **non-commercial** use only.
> - **Processing:** no pitch shifting. A radio filter on everything except Betty, loudness normalized to -11 LUFS (peak -1 dBTP).
> - **Quality check:** every XTTS clip was transcribed with Whisper large-v3 and compared with the target text. Proper names were matched phonetically. Failed clips were regenerated with other seeds and, if needed, a simplified spelling. No clip switches to another voice: if a clip still fails, the best take by the same speaker is used.
> - **Stress tone:** urgent calls (I'm hit, defending, missile launch, bug out, bingo, blue on blue, abort…) are voiced by the same speaker with a faster, tenser delivery and exclamation. The most energetic of several takes was picked (signal energy, pitch variation, tempo). Tower and AWACS only speak slightly faster on urgent calls. Betty stays calm; the player pilot (RVC) keeps the same tone throughout.
> - **Less repetition:** where the game itself picks randomly between files ("copy"/"roger", AWACS "hot" 1–4, "cannon"/"gun"), those files use different Turkish wording. Other lines cannot get random variants; see "Known limitations".

| Role | Voice |
|---|---|
| Player pilot | RVC (developer's voice) |
| Tower (ATC) | edge-tts Ahmet |
| AWACS | edge-tts Emel |
| Betty (F-16C warnings, cockpit voice, no radio filter) | XTTS-v2 "Suad Qasim" (female) |
| Tanker | XTTS-v2 "Damien Black" (male) |
| JTAC | XTTS-v2 "Eugenio Mataracı" (male) |
| Wingman 1 / 2 / 3 | "Kumar Dahl" (m) / "Daisy Studious" (f) / "Luis Moray" (m) |
| Flight member 1 / 2 / 3 | "Ferran Simen" (m) / "Henriette Usha" (f) / "Zacharie Aimilios" (m) |
| Ground crew | XTTS-v2 "Torcull Diarmuid" (male) |

**Tested DCS version:** 2.9.33.31054.1 (Windows 11).

**Source code:** https://github.com/Nakresss/dcs-turkce-ses-public

## Contents

| Folder | Contents |
|---|---|
| `1_Sesler/` | 7 voice mods, one folder each, OvGME/JSGME compatible |
| `2_TelsizMenusu_Istege_Bagli/` | `TurkceMenuYamasi.exe` + `telsiz_tr.csv` (this mod's translations only) |
| `LICENSE`, `LICENSE_CPML.txt` | Per-component license and the full Coqui Public Model License 1.0.0 text |

| Mod | Covers |
|---|---|
| `TurkceSesModu` | F-16C voice warnings (Betty) |
| `TurkceSesModu_ATC` | Tower and the player's tower calls |
| `TurkceSesModu_Wingman` | Wingman, flight members, player commands |
| `TurkceSesModu_AWACS` | AWACS |
| `TurkceSesModu_Tanker` | Tanker |
| `TurkceSesModu_JTAC` | JTAC |
| `TurkceSesModu_GroundCrew` | Ground crew |

Each mod works on its own, so you can install only the ones you want.

## Installation

**⬇️ Download:** [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

### 1. Voices (game files are not touched)

- **Manual:**
  1. Each mod folder in `1_Sesler` contains a `Mods` folder.
  2. Copy that `Mods` folder into `%USERPROFILE%\Saved Games\DCS\` and merge it with the existing one.
  3. Check the result: `Saved Games\DCS\Mods\resource\TurkceSesModu_ATC\entry.lua`, and so on for each mod.
- **OvGME / JSGME:** copy the mod folders into your OvGME mods directory, with `Saved Games\DCS` as the target, then enable them.

To check the install, look in `Saved Games\DCS\Logs\dcs.log` for lines starting with `Added sound path: ...TurkceSesModu_...`.

### 2. Radio menu and subtitles (optional; modifies game files)

1. Close DCS.
2. Run `2_TelsizMenusu_Istege_Bagli\TurkceMenuYamasi.exe`. It asks for administrator rights.
3. The DCS folder is detected automatically. If it is not found, use **DCS klasörü seç…** and pick the folder that contains `bin\DCS.exe`.
4. Press **Yükle** (Install).

What the tool changes:
- **Translated entries only:** in the game's language files, it sets Turkish translations only for the msgids listed in `telsiz_tr.csv`. Every other entry is left unchanged. The files are:
  - `l10n\<lang>\LC_MESSAGES\dcs.mo`
  - `l10n\<lang>\LC_MESSAGES\speeches.mo`
  - `Mods\aircraft\F-16C\l10n\<lang>\...\messages.mo`
- **Backup:** the original files are first backed up to `C:\ProgramData\TurkceMenuYamasi\`.
- **Main menu stays English:** the main menu, options and mission editor stay in English. Generic words that also appear there (On/Off, Formation, Wingman…) are not translated in the shared file.
  - The F-16C reads its radio menu from its own file, so it gets an almost fully Turkish menu.
  - Other aircraft may show some of those generic words in English.
- **Status:** **Durum** (Status) shows which files are currently patched.

**After every DCS update or repair**, the language files revert to the originals. Run the tool again and press **Yükle**. The updated file is backed up as the new original.

### Automatic re-patch (optional, off by default)

**Otomatik yama: Aç** (Auto patch: On), after **Yükle**:
- Registers a Windows Task Scheduler task named `TurkceMenuYamasi_Otomatik`. It runs with highest privileges because the files live under `Program Files`.
- A copy of the tool and `telsiz_tr.csv` is placed in `C:\ProgramData\TurkceMenuYamasi\program\`, so the task keeps working if you move the downloaded exe.
- The task runs silently (no window) **at logon** (after 2 minutes) and **every hour**.

Each run:
1. Compares the SHA-256 of the 3 patched language files with the recorded values.
2. Does nothing if they are still patched.
3. If a DCS update replaced a file, it **backs up the new file as the new original** and patches it again.
4. **While DCS is running** (DCS.exe present), it does not touch any file. It waits up to 50 minutes for the game to close, otherwise retries next hour.

Every run is logged to `C:\ProgramData\TurkceMenuYamasi\otomatik.log`.

**To turn it off:**
- Open the tool and press **Otomatik yama: Kapat** (Auto patch: Off). The task and the program copy are deleted.
- **Geri al** (Restore) also deletes the task.
- Manually: Task Scheduler → `TurkceMenuYamasi_Otomatik` → Delete.

## Antivirus warning

`TurkceMenuYamasi.exe` is packaged with PyInstaller, asks for administrator rights and modifies game files, so some AI-based antivirus engines may raise a false alarm.

- The source code is open: [`menu_yamasi/yamala.py`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/yamala.py).
- You can build the exe yourself from source ([`menu_yamasi/README.md`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/README.md)) or run it with Python instead: `python yamala.py`.
- SHA-256 of the exe in this release:
  `40593c0ef38540a9a9c2980444ec9db53ca48d982316d814412afe975bd6d350`
  VirusTotal scan: https://www.virustotal.com/gui/file/40593c0ef38540a9a9c2980444ec9db53ca48d982316d814412afe975bd6d350

To check on Windows: `Get-FileHash .\TurkceMenuYamasi.exe -Algorithm SHA256`

## Voice samples

| Role | Line | Listen |
|---|---|---|
| Betty (F-16C warning) | Burnu kaldır! Burnu kaldır! | [betty_burnu_kaldir.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/betty_burnu_kaldir.ogg) |
| Tower | İnişe izinlisiniz. | [kule_inise_izinlisiniz.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kule_inise_izinlisiniz.ogg) |
| AWACS | Durum raporu. | [awacs_durum_raporu.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/awacs_durum_raporu.ogg) |
| Wingman 1 (male) | Hedefe saldırıyorum. | [kanat_adami_erkek.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kanat_adami_erkek.ogg) |
| Wingman 2 (female) | Üsse dön. | [kanat_adami_kadin.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/kanat_adami_kadin.ogg) |
| Tanker | Temasa izin verildi. | [tanker_temasa_izin.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/tanker_temasa_izin.ogg) |
| JTAC | Atışa serbest. | [jtac_atisa_serbest.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/jtac_atisa_serbest.ogg) |
| Urgent call (wingman 1) | Füze atışı! | [acil_fuze_atisi.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/acil_fuze_atisi.ogg) |
| Player pilot (RVC) | Kalkış izni istiyorum. | [oyuncu_kalkis_izni.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/oyuncu_kalkis_izni.ogg) |

<!-- Screenshot: the Turkish radio menu will be added here. -->

## Uninstall

- **Voices:** delete the `TurkceSesModu*` folders from `Saved Games\DCS\Mods\resource\`, or disable them in OvGME.
- **Radio menu:** with DCS closed, run `TurkceMenuYamasi.exe` and press **Geri al** (Restore).
  - The originals are restored byte-for-byte and the backup folder is deleted.
  - If the backup is lost, DCS Launcher → **Repair** also restores the original files.

## Multiplayer (Integrity Check)

| Component | Status |
|---|---|
| Voices | Separate mods under `Saved Games`; no game file is modified. Only you hear them; other players hear their own audio. **Tested** on an online server (DCS 2.9.33.31054.1): works without problems. |
| Radio menu patch | **Modifies** the game's own language files. **Tested** on an online server (DCS 2.9.33.31054.1): the menu showed in Turkish and the connection was accepted. Server IC settings can differ; if a server rejects the connection, press **Geri al**, then re-install with **Yükle** afterwards. |

## Turkish callsigns

All callsigns are spoken in Turkish.

The radio menu, subtitles and mission editor keep the English names, for two reasons:
- These names come from the game's compiled database, not from translation files.
- Flight names share their entry with the mission editor, so the menu patch does not change them.

For example, a flight named "Enfield" in the editor is called "Yıldırım" on the radio.

| Spoken (Turkish) | Editor / menu | Type |
|---|---|---|
| Yıldırım | Enfield | Flight |
| Şahin | Springfield | Flight |
| Doğan | Uzi | Flight |
| Tay | Colt | Flight |
| Akbaba | Dodge | Flight |
| Bora | Ford | Flight |
| Çelik | Chevy | Flight |
| Pars | Pontiac | Flight |
| Balyoz | Hawg | Flight |
| Toros | Boar | Flight |
| Bodur | Pig | Flight |
| Hançer | Tusk | Flight |
| Engerek | Viper | Flight |
| Zehir | Venom | Flight |
| Sırtlan | Lobo | Flight |
| Akıncı | Cowboy | Flight |
| Ejder | Python | Flight |
| Çıngırak | Rattler | Flight |
| Panter | Panther | Flight |
| Kurt | Wolf | Flight |
| Gelincik | Weasel | Flight |
| Vahşi | Wild | Flight |
| Gölge | Ninja | Flight |
| Usta | Jedi | Flight |
| Arı | Hornet | Flight |
| Ahtapot | Squid | Flight |
| Öfke | Ragin | Flight |
| Lejyon | Roman | Flight |
| İğne | Sting | Flight |
| Divan | Jury | Flight |
| Şakacı | Jokey | Flight |
| Koç | Ram | Flight |
| Atmaca | Hawk | Flight |
| Şeytan | Devil | Flight |
| Damga | Check | Flight |
| Yılan | Snake | Flight |
| Barış Kartalı | Overlord | AWACS |
| Tılsım | Magic | AWACS |
| Sihirbaz | Wizard | AWACS |
| Odak | Focus | AWACS |
| Gecekuşu | Darkstar | AWACS |
| Pınar | Texaco | Tanker |
| Irmak | Arco | Tanker |
| Sarnıç | Shell | Tanker |
| Baltacı | Axeman | JTAC |
| Zifiri | Darknight | JTAC |
| Savaşçı | Warrior | JTAC |
| İşaretçi | Pointer | JTAC |
| Gözcü | Eyeball | JTAC |
| Ayışığı | Moonbeam | JTAC |
| Kamçı | Whiplash | JTAC |
| Parmak | Finger | JTAC |
| Nişangâh | Pinpoint | JTAC |
| Sansar | Ferret | JTAC |
| Şaba | Shaba | JTAC |
| Çapkın | Playboy | JTAC |
| Çekiç | Hammer | JTAC |
| Jaguar | Jaguar | JTAC |
| Azrail | Deathstar | JTAC |
| Örs | Anvil | JTAC |
| Ateşböceği | Firefly | JTAC |
| Avcı | Mantis | JTAC |
| Porsuk | Badger | JTAC |

The same table is in the source repository as [`satirlar/cagri_adlari.csv`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/satirlar/cagri_adlari.csv).

## Known limitations

- **Voice set:** the role mods cover the English (ENG) speech set, with flight members in the USA accent only.
- **Weapon and system names:** codes are read with Turkish letter names (GBU-12 → "ge be u on iki"). Named weapons are spelled phonetically (Maverik, Harm, Harpun, Ceysov…).
- **Callsigns:** the AWACS, tanker and JTAC callsigns were compiled from the known names. A `can't load wave` line in `dcs.log` shows any file that is still missing.
- **No random variants for a single message:**
  - `.sdef` files support random sample selection (`wave = {"a", "b", "c"}`, see `Doc\Sounds\example.sdef`).
  - Radio speech is not played through `.sdef`. `Scripts\Speech\common.lua` builds the file path directly (`result.directory = 'Speech/'` + language/role/voice folder) and the game plays those files in sequence.
  - Adding variants would require editing the game's Lua files; this mod does not modify game files.
  - Places where the game's Lua already picks randomly (`PhraseRandom`) use different wording.

## License

This mod and its voices are free; they may not be used commercially, sold, or tied to donations or advertising revenue.

The license is per component; see `LICENSE`:

| Component | License |
|---|---|
| Translations, CSV files, documentation, player-pilot RVC voice | CC BY-NC-SA 4.0 |
| XTTS-v2 voices (Betty, wingmen, flight members, tanker, JTAC, ground crew) | Coqui Public Model License 1.0.0, non-commercial use only; not relicensed. Full text: `LICENSE_CPML.txt` |
| Microsoft Edge TTS voices (tower, AWACS) and the player voice's source reading | Microsoft's terms of service; this package grants no separate license |
| TurkceMenuYamasi (source code and exe) | MIT |

DCS World is a trademark of Eagle Dynamics SA. This mod is not affiliated with Eagle Dynamics and contains no ED files.
