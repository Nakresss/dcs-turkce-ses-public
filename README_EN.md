# Turkish Voice Mod v1.1.0-beta2 (DCS World)

## ⬇️ Download: [TurkceSesModu_v1.1.0-beta2.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/tag/v1.1.0-beta2) (beta: aircraft, carrier and tank voices)

Stable release (without aircraft voices): [TurkceSesModu_v1.0.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/latest)

This mod replaces DCS World radio communications with Turkish. It covers the tower (ATC), the player's radio calls, wingman and flight members, AWACS, tanker, JTAC, ground crew and the F-16C voice warnings (Betty). **v1.1.0-beta adds cockpit warnings for 20 more aircraft and the crew of some of them** ([list](#supported-modules)); **v1.1.0-beta2 adds Supercarrier and Combined Arms.** An optional tool also translates the in-game radio menu (F1–F10) and the radio subtitles into Turkish.

> **This mod and its voices are free; they may not be used commercially, sold, or tied to donations or advertising revenue.**

> **Voice sources:**
> - **Player pilot:** source text-to-speech by **Microsoft Edge TTS** (`edge-tts`), voice conversion by **RVC** (Retrieval-based Voice Conversion, a model trained on the developer's own voice). The Turkish lines were read with edge-tts first, then converted to the developer's voice with RVC.
> - **Tower (ATC) and AWACS:** **Microsoft Edge TTS** (`edge-tts`; `tr-TR-AhmetNeural`, `tr-TR-EmelNeural`). No conversion.
> - **All other roles and Betty** (wingmen, flight members, tanker, JTAC, ground crew, voice warnings and crew of all aircraft): **Coqui XTTS-v2** built-in speakers, `language="tr"`. **No real person's voice was cloned.** XTTS-v2 output is covered by the **Coqui Public Model License (CPML)**: **non-commercial** use only.
> - **Processing:** no pitch shifting. Radio calls have a radio filter, cockpit warnings have none, and aircraft crew have a light intercom filter. In v1.1.0-beta every clip was raised to the highest level reachable without distortion (light compressor and true-peak limiter): -8.1 LUFS on average (v1.0: -11), peak at most -0.5 dBTP.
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
| Aircraft crew (George, Mi-8, OH-58D) | XTTS-v2 "Filip Traverse" (male), intercom filter |
| Carrier: Marshal / LSO (Paddles) | XTTS-v2 "Ludvig Milivoj" / "Adde Michal" (m) |
| Carrier: Approach and Tower / Departure | XTTS-v2 "Gitta Nikolina" / "Narelle Moon" (f) |
| Player pilot talking to the carrier | XTTS-v2 "Ige Behringer" (not the RVC voice) |
| Tank commander 1 / 2, gunner, loader | XTTS-v2 "Aaron Dreschner" / "Royston Min", "Xavier Hayasaka", "Marcos Rudaski"; intercom filter |
| Aircraft warnings | A different XTTS-v2 female voice per aircraft family, see "Supported modules" |

**Tested DCS version:** 2.9.33.31054.1 (Windows 11). This covers the v1.0 mods; the new aircraft voices have not been tested in game yet.

**Source code:** https://github.com/Nakresss/dcs-turkce-ses-public

## Contents

| Folder | Contents |
|---|---|
| `1_Sesler/` | 7 voice mods, one folder each, OvGME/JSGME compatible |
| `2_TelsizMenusu_Istege_Bagli/` | `TurkceMenuYamasi.exe` + `telsiz_tr.csv` (this mod's translations only) |
| `3_Ucaklar/` | Voices of aircraft whose lines come from game files or the manual, plus Supercarrier and Combined Arms (11 mods) |
| `4_Ucaklar_Deneysel/` | Experimental: aircraft translated from file names only (6 mods, names end in `_DENEYSEL`) |
| `test_ucaklar.md` | Test guide: how to trigger each warning |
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

## Supported modules

Radio calls (tower, AWACS, wingmen…) are Turkish in every aircraft. This table lists the aircraft's **own** voices. Numbers are file counts.

| Aircraft | Warnings | Crew | Menu | Status | Mod and voice |
|---|---|---|---|---|---|
| F-16C | 13 | – | ✔ | ✅ tested in game in v1.0 | `TurkceSesModu`, "Suad Qasim" |
| F/A-18C | 24 (10 confirmed) | – | ✔ | 🟡 needs testing | `TurkceSesModu_FA18C`, "Camilla Holmström" |
| AH-64D | 177 | George: 490 | ✔ | 🟡 needs testing | `TurkceSesModu_AH64D`, "Nova Hogarth"; `TurkceSesModu_AH64D_George` |
| MiG-29A Fulcrum | 104 | – | ✔ | 🟡 needs testing | `TurkceSesModu_MiG29A`, "Asya Anara" |
| F-15C, Su-25, Su-25T, Su-27, Su-33, MiG-29 (FC) | 43, shared | – | Su-25T ✔, others common entries | 🟡 needs testing | `TurkceSesModu_FC_Ortak`, "Gracie Wise" |
| A-10A, A-10C, A-10C II | 8 each | – | common entries | 🟡 needs testing | `TurkceSesModu_A10`, "Badr Odhiambo" |
| Ka-50, Ka-50 III | 45 each | – | common entries | 🟡 needs testing | `TurkceSesModu_Ka50`, "Vjollca Johnnie" |
| Mi-8MTV2 | 38 | 282 (checklist, procedures, sling load) | common entries | 🟡 needs testing | `TurkceSesModu_Mi8`, "Tanja Adelina"; `TurkceSesModu_Mi8_Murettebat` |
| Mi-24P | 34 | none (no Petrovich speech visible) | common entries | 🧪 experimental | `TurkceSesModu_Mi24P_DENEYSEL`, "Alexandra Hisakawa" |
| CH-47F | 74 | – | common entries | 🧪 experimental | `TurkceSesModu_CH47F_DENEYSEL`, "Alma María" |
| OH-58D | 58 | AI copilot: 107 | common entries | 🧪 experimental | `TurkceSesModu_OH58D_DENEYSEL`, "Barbora MacLean"; `TurkceSesModu_OH58D_Murettebat_DENEYSEL` |
| C-130J | 40 | – | common entries | 🧪 experimental | `TurkceSesModu_C130J_DENEYSEL`, "Rosemary Okafor" |
| F-15E | 15 | – | common entries | 🧪 experimental | `TurkceSesModu_F15E_DENEYSEL`, "Sofia Hellen" |

| Module | Speech | Menu | Status | Mod |
|---|---|---|---|---|
| Supercarrier | 428: Marshal, Approach and Tower, Departure, LSO and the pilot's carrier calls | ✔ menu and subtitles | 🟡 needs testing | `TurkceSesModu_Supercarrier` |
| Combined Arms | 94: tank commander, gunner, loader (English and Russian sets) | radio menu ✔ | 🟡 needs testing | `TurkceSesModu_CombinedArms` |

- **Supercarrier:** the deck crew only uses hand signals in the game, so there are no speech files to translate. There is no separate "Air Boss" voice either; the Approach/Tower role speaks the tower lines.
- **Combined Arms:** the lines are not written in any script and were translated from file and event names. The 7 strings in the module's own language file (`AUTOMATIC TRANSMISSION`, `COMPUTE FIRING SOLUTION`, `Fixed compass scale`, `Fixed units body`, `Fixed units turret`, `PLATFORM SHAKE`, `TARGET INFO`) are vehicle and sight settings, not radio text, and stay in English on purpose. Words shared with the mission editor (ROE, Formation, Column…) also stay in English.

- **Menu:** ✔ the aircraft's own radio menu is translated. "Common entries": if the aircraft's language file exists on your PC, the patch tool translates the shared menu entries there; a few aircraft-specific lines may stay in English.
- **Where the text comes from:** each line's confidence is listed in the CSVs under [`satirlar/ucaklar/`](https://github.com/Nakresss/dcs-turkce-ses-public/tree/main/satirlar/ucaklar).
  - `KESİN` (confirmed): the original text is written in a game script or the manual.
  - `KESİN-ANLAM` (meaning confirmed): a game script calls the file by a self-explanatory key, but the original sentence is not visible. All George lines are in this group.
  - `TAHMİN` (guess): translated from the file name only.

> ⚠️ **Experimental aircraft:** I do not own the aircraft in `4_Ucaklar_Deneysel`. Their lines were translated from file names and have never been tried in game. Expect wrong lines, lines that stay in English, or lines that do not play. If something goes wrong, just delete that mod folder.

**Please help:** try your aircraft and send an [aircraft test report](https://github.com/Nakresss/dcs-turkce-ses-public/issues/new?template=ucak_test_raporu.yml) (English is fine). How to trigger the warnings: **[Test guide](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/test_ucaklar.md)**.

## Unsupported aircraft

| Aircraft | Reason |
|---|---|
| TF-51D, P-51D, P-47D, Spitfire, Mosquito, Bf 109K-4, Fw 190A-8, Fw 190D-9, F4U-1D, La-7, MiG-15bis, F-86F, F-5E (including the FC versions of these three), L-39, UH-1H, Yak-52, F-104, Mirage F1 | Their sound lists contain no speech, only engine sounds, switches and warning tones. |
| F-100D | It has only 12 ground crew files, and their names (`crew_01`…) do not show what is said. |
| F-14, F-4E, AJS37 (Heatblur); M-2000C, AV-8B, MiG-19P (RAZBAM); MiG-21bis, Christen Eagle II (Magnitude 3); JF-17 (Deka); C-101 (AvioDev); SA342 (Polychop); MB-339 (IndiaFoxtEcho); I-16 (OctopusG); Hawk (VEAO) | Third-party modules: their cockpit sounds are not in the game's shared file lists, and I do not have the modules installed. |

Radio calls are still Turkish in these aircraft.

## Installation

**⬇️ Download:** [TurkceSesModu_v1.1.0-beta2.zip](https://github.com/Nakresss/dcs-turkce-ses-public/releases/tag/v1.1.0-beta2)

### 1. Voices (game files are not touched)

- **Manual:**
  1. Each mod folder in `1_Sesler` contains a `Mods` folder. Install your aircraft's mod from `3_Ucaklar` or `4_Ucaklar_Deneysel` the same way.
  2. Copy that `Mods` folder into `%USERPROFILE%\Saved Games\DCS\` and merge it with the existing one.
  3. Check the result: `Saved Games\DCS\Mods\resource\TurkceSesModu_ATC\entry.lua`, and so on for each mod.
- **OvGME / JSGME:** copy the mod folders into your OvGME mods directory, with `Saved Games\DCS` as the target, then enable them.

If v1.0 is installed, overwrite the folders with the same names; the `1_Sesler` lines are the same, only louder.

> **If the voices are still too quiet**, raise the Radio/Cockpit level in DCS → Options → Audio. In the F-16C, turn up the COMM1/COMM2 knobs on the AUDIO panel.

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
  - `Mods\aircraft\<aircraft>\l10n\<lang>\...\messages.mo` for the aircraft installed on your PC
- **Backup:** the original files are first backed up to `C:\ProgramData\TurkceMenuYamasi\`.
- **Main menu stays English:** the main menu, options and mission editor stay in English. Generic words that also appear there (On/Off, Formation, Wingman…) are not translated in the shared file.
  - Aircraft read their radio menu from their own file first, so the F-16C, F/A-18C, AH-64D, MiG-29A, Su-25T and TF-51D get an almost fully Turkish menu.
  - In other aircraft the common menu entries are translated; a few aircraft-specific lines may stay in English.
  - An aircraft without a language file is skipped and no new file is created. If you install an aircraft later, press **Yükle** again (automatic re-patch does this for you).
- **Status:** **Durum** (Status) shows which files are currently patched.

**After every DCS update or repair**, the language files revert to the originals. Run the tool again and press **Yükle**. The updated file is backed up as the new original.

### Automatic re-patch (optional, off by default)

**Otomatik yama: Aç** (Auto patch: On), after **Yükle**:
- Registers a Windows Task Scheduler task named `TurkceMenuYamasi_Otomatik`. It runs with highest privileges because the files live under `Program Files`.
- A copy of the tool and `telsiz_tr.csv` is placed in `C:\ProgramData\TurkceMenuYamasi\program\`, so the task keeps working if you move the downloaded exe.
- The task runs silently (no window) **at logon** (after 2 minutes) and **every hour**.

Each run:
1. Compares the SHA-256 of the patched language files with the recorded values.
2. Does nothing if they are still patched.
3. If a DCS update replaced a file, it **backs up the new file as the new original** and patches it again.
4. **While DCS is running** (DCS.exe present), it does not touch any file. It waits up to 50 minutes for the game to close, otherwise retries next hour.

Every run is logged to `C:\ProgramData\TurkceMenuYamasi\otomatik.log`.

**To turn it off:**
- Open the tool and press **Otomatik yama: Kapat** (Auto patch: Off). The task and the program copy are deleted.
- **Geri al** (Restore) also deletes the task.
- Manually: Task Scheduler → `TurkceMenuYamasi_Otomatik` → Delete.

## If the radio stays in Russian or another language

- DCS picks the radio language from the unit's country; this mod replaces the English speech set with Turkish.
- Aircraft that belong to Russia or other countries that do not use English (e.g. Su-33, Su-25) keep their original radio language.
- **Fix:** in the Mission Editor, set the aircraft's country to "Combined Joint Task Forces" (or another country that uses English).

## Antivirus warning

`TurkceMenuYamasi.exe` is packaged with PyInstaller, asks for administrator rights and modifies game files, so some AI-based antivirus engines may raise a false alarm.

- The source code is open: [`menu_yamasi/yamala.py`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/yamala.py).
- You can build the exe yourself from source ([`menu_yamasi/README.md`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/menu_yamasi/README.md)) or run it with Python instead: `python yamala.py`.
- SHA-256 of the exe in this release:
  `d0dbe0bc1de5b6a14c127c8d0d2748b72b4d697681b1d0d478b97776cfea1570`
  (TurkceMenuYamasi 1.1.1. You can search for this value on VirusTotal or upload the exe yourself.)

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
| Carrier: Marshal | On milde gemiyi görünce bildir. | [gemi_marsal.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/gemi_marsal.ogg) |
| Carrier: LSO | Hizaya sağ! | [gemi_lso_hizaya_sag.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/gemi_lso_hizaya_sag.ogg) |
| Tank commander | Nişancı, zırh delici, tank! | [tank_komutani.ogg](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/docs/ornekler/tank_komutani.ogg) |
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
| Deniz Kurdu | Old Salt | Carrier |
| Komutan | Ike | Carrier |
| Altın Pençe | Gold Eagle | Carrier |
| Yaman Süvari | Rough Rider | Carrier |
| Birlik | Union | Carrier |
| Cengâver | Warfighter | Carrier |
| Cesaret | Courage | Carrier |
| Yalnız Er | Lone Warrior | Carrier |
| Özgürlük | Freedom | Carrier |
| İntikam | Avenger | Carrier |
| Marşal | Marshal | Carrier role |
| Kule | Tower | Carrier role |
| Yaklaşma | Approach | Carrier role |
| Gemi | Mother | Carrier role |

The same table is in the source repository as [`satirlar/cagri_adlari.csv`](https://github.com/Nakresss/dcs-turkce-ses-public/blob/main/satirlar/cagri_adlari.csv).

## Known limitations

- **New aircraft, carrier and tank voices (v1.1.0-beta and beta2)** have not been tested in game yet. The game reading such voices from a `Saved Games` mod is confirmed for the F-16C and expected for the others.
- **Russian voice folder:** in Russian aircraft and the Mi-8 the game may use the Russian folder, depending on the cockpit language or country. The aircraft mods put the same Turkish clips there too, so you hear Turkish with the native language setting as well.
- **Loudness:** the 752 unique clips whose automatic check (Whisper) score had dropped after the level increase were re-processed with a lighter boost in v1.1.0-beta2; their scores are back to the earlier level. They may sound slightly quieter than the rest.
- **FC aircraft:** the game files do not say which of the 43 shared warnings each aircraft uses.
- **Voice set:** the role mods cover the English (ENG) speech set, with flight members in the USA accent only.
- **Weapon and system names:** codes are read with Turkish letter names (GBU-12 → "ge be u on iki"). Named weapons are spelled phonetically (Maverik, Harm, Harpun, Ceysov…).
- **Callsigns:** the AWACS, tanker and JTAC callsigns were compiled from the known names. A `can't load wave` line in `dcs.log` shows any file that is still missing.
- **No random variants for a single message:**
  - `.sdef` files support random sample selection (`wave = {"a", "b", "c"}`, see `Doc\Sounds\example.sdef`).
  - Radio speech is not played through `.sdef`. `Scripts\Speech\common.lua` builds the file path directly (`result.directory = 'Speech/'` + language/role/voice folder) and the game plays those files in sequence.
  - Adding variants would require editing the game's Lua files; this mod does not modify game files.
  - Places where the game's Lua already picks randomly (`PhraseRandom`) use different wording.
- **Pilot calls to the carrier and tower** are played by message type; AI pilots may use the same voices.

## License

This mod and its voices are free; they may not be used commercially, sold, or tied to donations or advertising revenue.

The license is per component; see `LICENSE`:

| Component | License |
|---|---|
| Translations, CSV files, documentation, player-pilot RVC voice | CC BY-NC-SA 4.0 |
| XTTS-v2 voices (all aircraft warnings and crew, wingmen, flight members, tanker, JTAC, ground crew) | Coqui Public Model License 1.0.0, non-commercial use only; not relicensed. Full text: `LICENSE_CPML.txt` |
| Microsoft Edge TTS voices (tower, AWACS) and the player voice's source reading | Microsoft's terms of service; this package grants no separate license |
| TurkceMenuYamasi (source code and exe) | MIT |

DCS World is a trademark of Eagle Dynamics SA. This mod is not affiliated with Eagle Dynamics and contains no ED files.
