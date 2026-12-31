# JoeyOS

[![Join our Discord](https://img.shields.io/badge/Discord-Join%20our%20Community-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://joeysrh.link/discord)

AI was used for the entire app - this is a personal project just for me and not meant for wide distribution.

An Android home-screen launcher for retro gaming. Shows a customisable wallpaper with a dock of system icons that each launch an assigned emulator app.

It's a very simple launcher - no artwork scraping, no games lists, none of that. You have your emulators, they'll show your most recently played up to 20, you launch and play. Quick, easy, simple. 

This was created for my personal use, and while it may work for a lot of people's setups, it likely will break or be broken. I don't really have plans to make this a whole thing, but if you want to use it as I update it, feel free!

## Screenshots

![The JoeyOS home screen: wallpaper, clock and the dock of emulators](https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/home.jpg)

The home screen with your own wallpaper and the dock along the bottom: your favourite game first, then Recently Played, the Play Retro Games Club, then your emulators and apps. Above the dock is the selected icon's most recently played game (here, Ocarina of Time in Joey64).

<table>
<tr>
<td width="50%" align="center"><b>App Drawer</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/app-drawer.jpg" width="100%" alt="The App Drawer: every app, with search at the top"></td>
<td width="50%" align="center"><b>Settings</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/settings.jpg" width="100%" alt="Settings, Appearance tab: wallpaper, dock icon size and dock order"></td>
</tr>
<tr>
<td width="50%" align="center"><b>RetroAchievements</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/retroachievements.jpg" width="100%" alt="The RetroAchievements tab: your totals, what you are playing and recent awards"></td>
<td width="50%" align="center"><b>Tools</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/tools.jpg" width="100%" alt="Tools: BIOS check, ROM patching, playlists, compression and RetroAchievements romhacks"></td>
</tr>
<tr>
<td width="50%" align="center"><b>Android ports</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/ports.jpg" width="100%" alt="Android ports: ports of games you own, with RetroAchievements"></td>
<td width="50%" align="center"><b>Play Retro Games Club</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/club.jpg" width="100%" alt="The Play Retro Games Club popup: Game of the Week, Game of the Month, Romhack of the Month and Game of the Season"></td>
</tr>
</table>

**Second screen** (on dual-screen handhelds like the AYN Thor):

<table>
<tr>
<td width="50%" align="center"><b>Apps</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/second-screen-apps.jpg" width="100%" alt="Apps: your apps on the second screen"></td>
<td width="50%" align="center"><b>Achievements</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/achievements.jpg" width="100%" alt="Achievements: your RetroAchievements stats and what you are playing"></td>
</tr>
<tr>
<td width="50%" align="center"><b>Now playing</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/now-playing.jpg" width="100%" alt="Now playing: achievements, subsets, progress and time to beat"></td>
<td width="50%" align="center"><b>Guide</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/guide.jpg" width="100%" alt="Guide: the guide you are reading, the manual, your video and everything saved for the game"></td>
</tr>
<tr>
<td width="50%" align="center"><b>Club</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/club-second-screen.jpg" width="100%" alt="The Club tab: each game with its rating, time to beat and how many beat it"></td>
<td width="50%" align="center"><b>Manual</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/manual.jpg" width="100%" alt="A game manual, open on its map page"></td>
</tr>
</table>

More pictures of the Guide are [below](#guides).

## Things you really should know
- This assumes you are using ES-DE (EmulationStations) ROM folders naming - folder named ROMs on your internal storage or SD card, with the ES-DE system folders inside (see here: https://github.com/JoeysRetroHandhelds/joeys-rom-folders). If a storage has no ROMs folder, JoeyOS looks for one under another name that has console folders with games in them. Full console names such as Dreamcast or Super Nintendo work too
- Emulator folders (PPSSPP, Azahar, CEMU, DuckStation, M64Plus, ARMSX2 and Dolphin's own) can be at the top of your internal storage or SD card, or one folder in. If yours has another name, JoeyOS recognizes it by what's inside
- For RetroArch to work, you must have a RetroArch folder on your internal storage, and saves/states inside
- Quit a RetroArch game in RetroArch's menu before starting another one. If a game is still open in RetroArch, even in the background, RetroArch may crash when JoeyOS starts the next one. The Club tab on the second screen asks **Is RetroArch still open?** when you start a RetroArch game from it after another one
- For PPSSPP to work, you must have a PPSSPP folder on your internal storage or SD card
- For MelonDualDS to work, keep your saves beside your DS games (its default), or in a folder called MelonDS, MelonDualDS or WatermelonDS on your internal storage or SD card. A game shows in Recently Played once it has a save or a save state
- For Dolphin to work, your device must be able to access Android/data storage
- For NetherSX2 to work, you must be using NetherSX2 with the root storage patch and you must have a folder called NetherSX2 exactly on your internal storage
- For ARMSX2 to work, you must have its data folder on your internal storage or SD card
- For Azahar to work, you must have an Azahar folder on your internal storage or SD card. A game shows in Recently Played once it has a save or a save state
- For CEMU to work, you must have a CEMU folder on your internal storage or SD card
- For Eden and Peanuts Native to work, your device must be able to access Android/data storage
- For Vita3K to work, you must have a folder called Vita3K exactly on your internal storage or SD card
- For DuckStation (the official app, including the new beta), your device must be able to access Android/data storage, where DuckStation keeps its play history. Recently Played shows every game you've played in it, saved or not. Duckstation-Patch (https://github.com/JoeysRetroHandhelds/duckstation-patch) also works, with a folder called DuckStation on your internal storage or SD card
- For APS3E to work, your device must be able to access Android/data storage
- Joey64 (N64) is the first choice for N64 when it's installed (you can pick another in **Settings › Emulators**). For its Recently Played, your device must be able to access Android/data storage, where Joey64 keeps its recent games
- For M64Plus FZ to work, you must have an M64Plus folder on your internal storage or SD card 
- For ARMSX3 to work, you must have a folder called ARMSX3 exactly on your internal storage or SD card (with its recent_games.json inside), or your device must be able to access Android/data storage
- For Flycast to work, you must have a folder called Flycast on your internal storage or SD card (or whichever home folder you picked in Flycast), or your device must be able to access Android/data storage
- For DroidDeck to list its installed games, in DroidDeck go to Games > Frontend files > Sync all game files to folder and pick a folder (ROMs/steam is easiest). JoeyOS finds the folder on its own
- For GameNative to list its installed games, in GameNative go to Settings > Interface > Frontend Sync and pick a folder for each store you use (Steam, Epic, GOG, Amazon, custom games). JoeyOS finds the folders on its own
- DroidDeck and GameNative don't keep a play history JoeyOS can read, so their Recently Played shows the games you started from JoeyOS first, then the rest of your installed games
- Bachata S4 (PS4) shows on the dock and opens the emulator, but doesn't have Recently Played yet
- HakuX (original Xbox) shows on the dock and opens the emulator. It keeps its play history private, so it doesn't have Recently Played. Put your games in ROMs/xbox
- No other emulators outside of these have been configured to work

---

## Setting JoeyOS as your home screen

After installing the APK, press the **Home** button. Android will ask which launcher to use. Choose **JoeyOS** and tap **Always**.

---

## Using the app

JoeyOS runs full screen. Swipe in from an edge to see the status and navigation bars.

The first time you reach the home screen, a short tour lights up the dock, the Apps and Settings buttons, the second screen and the panel over games, one at a time. You can see it again in **Settings → Tools → Show the tour**.

- **D-pad** or **L1 / R1** → move along the dock; **L2 / R2** → jump five at a time (or change row, with **Icons per row** on)
- Press **A** → opens the emulator
- **Long-press the wallpaper**, tap the **Settings cog** (top-left), or press **Start** → opens Settings
- **Swipe up** on the wallpaper, **tap the grid icon** (top-left) or press **B** → opens the App Drawer
- **Long-press an app** or press **Y** → opens the Recently Played menu
- **Dock icons**: in the App Drawer, press **Start** on a dock app (or long-press it) and choose **Dock icon** to show a system icon instead of the app's own. Pick the system, then the style and colour you like; you can then use that style for every dock app in one go. Recently Played and Favorites follow the style your dock apps use, or you can set their own in **Settings › Appearance**. Icons download the first time you pick them
- **Icons from a folder**: in the same Dock icon window, **Icons from a folder** takes a folder of your own pictures and puts each one on the right app. Name a file after the app (`retroarch.png`, `duckstation.png`) or after a console (`ps2.png`, `gamecube.png`, `3ds.png`); a console's picture goes on the emulator you use for it and moves if you change that emulator. `recent`, `favorite`, `club` and `ports` name JoeyOS's own tiles. Before anything changes you get the list of matches to tick or untick. The pictures are kept in your Google backup and sync
- Press **X** → launches your most recently played game directly
- In the App Drawer, press **Start** on an app (or long-press it) → App Info, or add/remove it from the dock
- In Settings or the App Drawer, tap the **✕** (top-right) or press **B** → back to the home screen
- In any popup, **A** selects and **B** goes back
- In a search box, press **A** to start typing and **B** to stop. The keyboard's **Done** takes you to the results

### Updates
JoeyOS checks GitHub for a new version when it starts and every 15 minutes after that, and offers to install it. You can also check any time from **Settings → Tools → Check for updates**.

### Settings → Appearance
- Adjust dock icon size
- **Icons per row**: show the dock one row at a time. **Up / Down**, **L2 / R2** or a sideways swipe changes row
- Hide the Recently Played or Favorites tile: open it under **Tiles in the dock** and turn off **Show in the dock**
- Reorder the dock
- Show/hide the recent title
- Show/hide the clock
- Set how many recently played games to show
- Set a dock background
- Set the dock title size
- **Wallpaper**: one row showing your current wallpaper; press **A** to pick a built-in one or add your own
- **Play Retro Games Club**: Off (the default), on the Dock, on the Bottom screen (the Panel on single-screen handhelds; on dual-screen ones Bottom covers the Panel too), or Both. See below
- **Ports in the dock**: a Ports icon that shows once you've installed a port. Press **A** for the Ports screen, **Y** for your installed ports
- **Panel over games**: see below, including **Panel size** for each screen

Highlight a setting to see a line explaining it.

### Settings → Emulators
- Every console you have an emulator for, with the emulator JoeyOS uses for it. **Automatic** (the default) picks for you and shows which one it picked, for example "Automatic (Joey64)"
- Press **A** on a console to choose another: any standalone emulator you have for it, or a RetroArch core. This is what Recently Played and the Play Retro Games Club use to open your games
- **Search** at the top: type a console or an emulator and the list narrows as you type
- RetroArch games only load if the chosen core is actually installed in RetroArch

### Settings → RetroAchievements
- Log in with your RetroAchievements account: enter your username and API key, then press **Connect**
- Once you're in, it's the same Achievements page as the second screen's (see below): your points, what you're playing, recent awards, "Almost there", awards by year, your fastest beats and a search of every game. Press A on any game for its achievements
- **Account** (top right): **Count achievements** (Both, Hardcore or Casual), **Hide achievement spoilers**, refresh and log out
- **Count achievements** decides which unlocks count everywhere: on both screens, in the panel, in Currently playing, awards, points and each game's list. With Hardcore, casual unlocks show as locked (you can still earn them in hardcore), and the other way round with Casual. Changing it in one place changes it everywhere
- If you're offline, you still see your achievements from last time
- **Offline achievements from RAOfflineProxy** (shows when RAOfflineProxy is installed): turn it on and allow it. Then, while you play offline through RAOfflineProxy, Now playing still shows your game, and unlocks waiting to upload are marked as waiting. They turn into normal unlocks once the proxy uploads them
- JoeyOS asks for it once by itself when it sees RAOfflineProxy installed and you're logged in, so you don't have to find the switch
- Turning it on also looks through the games in your ROMs folders, finds the ones RetroAchievements has achievements for, and saves their achievement lists, so each game's page opens offline too. Games with a saved list show **Offline ready**. It runs again once a day for new games, and only while JoeyOS is on screen, so it never slows down a game. A saved list is only downloaded again when RetroAchievements changes that game's set (new achievements or a revision), so the daily check takes seconds

### Settings → Tools
The tools never change your original games, and only remove them if you choose to when compressing.
- **Check BIOS files**: shows which consoles have the BIOS they need and which are missing one
- **Patch a ROM**: applies a romhack or translation patch (IPS, UPS, BPS, PPF, APS, xdelta). You name the new file and choose to save it next to the original or in Downloads. Tick **Save compressed** to get a zip (or CHD/RVZ/ZCCI) instead of the raw file
- **Generate .m3u playlists**: turns multi-disc games into one playlist each, so each game shows once. Can be undone
- **Compress ROMs**: zips cartridge games and converts discs to CHD, GameCube/Wii to RVZ, 3DS to ZCCI and full Xbox disc images to XISO (games already in XISO are left alone). Can be undone
- **RetroAchievements romhacks**: finds hacks and translations with achievements for the games you own, and creates the patched game for you. Only the versions RetroAchievements gives achievements for are listed. **Search** finds a game or a hack by name. **Show** switches between hacks for games you have, games you don't have, or all of them, and pressing **A** on a hack you can't make yet says which version of the game it needs. When a hack comes in several versions, the latest is marked **Newest**. For a game with a patch per disk, **Patch all disks** does them in one go
- **ScreenScraper account** (optional): game manuals download from ScreenScraper without an account. Sign in with your own (free at screenscraper.fr) for a higher daily limit, and for when ScreenScraper is only open to its members. It's checked with ScreenScraper before it's saved, kept encrypted, and never backed up
- **Android ports**: finds Android ports, recompilations and decompilations of games, with Search and three views: **Games I own**, **Installed** and **All**. Installs one in a click, or opens its release page if it has no APK. On an installed port, **A** offers Play, Update (when there's a newer release) and Uninstall. Emulators aren't listed here (set those up in **Settings → Emulators**). The list comes from the Quiver Launcher, Recompa and Decomp Buddy catalogs and is updated daily
  - **Achievements: RetroAchievements** shows only ports with RetroAchievements built in. Each port shows the game's set and how many you've earned. Ports use the original game's set, in casual mode only, and each port signs in to RetroAchievements in its own settings
  - A port with RetroAchievements opens like a game: the second screen shows Now playing with its achievements once you're signed in inside the port
- **Show the tour**: the first-time tour again
- **Check for updates** and **Share log** (send this to me if something goes wrong). Share log makes a zip file you can save with Files or attach to an email or a Discord message. The log is also saved in **Internal storage › JoeyOS**

---

## Google backup and sync
In **Settings › Tools › Google backup**, sign in with Google and JoeyOS keeps your whole setup in your own Google Drive, in a hidden area only JoeyOS can see (it can't see your other Drive files, and they can't see it).

- **What's kept**: every setting and choice, your dock and emulator assignments, dock icons, custom wallpapers, second screen settings, downloaded guides and where you are in them, saved videos, hunted achievements, and your RetroAchievements login
- **What isn't**: emulators' own settings, saves and games, caches that download again, and a few things that belong to one device (like which game is your favourite)
- **Backups**: each device keeps its own. Changes go up within about a minute, and a copy of each day's settings is kept for a week. **Restore…** lists every device's backup, to restore onto this device or copy one device's setup to another; **Earlier days…** undoes a settings change
- **Sync with my other devices**: devices with it on share one setup, and a change on one reaches the others within a minute or two. Devices with it off keep their own setup
- Game paths on an SD card are matched to each device's own card, or to the same place in internal storage
- **Delete my backups…** removes everything JoeyOS keeps in your Drive. Backup needs Google sign-in, which some handhelds don't have

## Panel over games

<table>
<tr>
<td width="50%" align="center"><b>Now playing</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/panel.jpg" width="100%" alt="The panel over a game: Now playing for Jeanne D&#39;Arc slid in from the left, the game still showing beside it"></td>
<td width="50%" align="center"><b>Guide</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/panel-guide.jpg" width="100%" alt="The panel over Captain Toad: Treasure Tracker with its walkthrough open"></td>
</tr>
</table>

JoeyOS can show the second screen's pages over the game you're playing, on any handheld: your achievements, the game's guide and its info, without leaving the game. During a game started from JoeyOS, swipe in from the left edge to open it, and press B (or tap beside it) to close it. Your controller works in it, and in a guide the D-pad, L2 / R2 and the sticks scroll. On a dual-screen handheld it's there alongside the real second screen: while the panel is open, the controller scrolls its guide, and once it's closed, the second screen's.

It has the same tabs as the second screen: Apps, Achievements and Now playing (when you're logged in to RetroAchievements), Club (if you turn it on for the Panel), Settings and Guide. Its own Settings tab has its choices, including whether a guide's bars hide until you tap the page.

It's off until you choose it. On a single-screen handheld JoeyOS offers it during first-time setup (or once on the home screen if you already had JoeyOS). On any handheld it's in **Settings → Appearance → Panel over games**. It needs **JoeyOS screens** switched on in Android's Accessibility settings: JoeyOS takes you there. Android will warn that it can see and control the screen. JoeyOS uses it only to draw the panel and notice which app is in front: it reads nothing on screen, types nothing and never sees your buttons.

**Android says "App was denied access"?** On Android 13 and newer, an app installed from a downloaded APK has to be allowed first. Open JoeyOS's App info (JoeyOS offers a button), tap **⋮** in the top right, then **Allow restricted settings**, and switch on JoeyOS screens again.

**Panel size**: Full (the default), Large, Medium or Small, set separately for each screen in **Settings → Appearance → Panel over games** or in the panel's own Settings tab. Below Full, the game shows beside the panel, and tapping it closes the panel.

**Dual-screen handhelds**: when a DS or 3DS game uses both screens, or the emulator puts its own page on the bottom one (ARMSX2, Joey64 and Peanuts Native do), swipe in from the bottom screen's left edge to open the panel there instead (Android 11 and newer). Opening an app from the panel brings JoeyOS's second screen back.

The panel only works while an emulator or a game started from JoeyOS is running, so other apps keep their left edge. If you leave a game with Home and go back to it from Recents, the panel works there too.

## Play Retro Games Club

The games the Play Retro Games Club community is playing right now: Game of the Week, Game of the Month, Romhack of the Month, Game of the Season and any special event. It's off until you turn it on in **Settings → Appearance → Play Retro Games Club**: on the Dock, on the Bottom screen (dual-screen handhelds) or in the Panel over games (single-screen handhelds), or Both.

- **On the dock**: a club icon after Recently Played. Press **A** for the list. A game you have shows its console in blue and **A** starts it with your emulator for that console. One you don't have is greyed out and says why (not in your games, or no emulator for it). With RetroAchievements signed in, a game you've finished is marked Beaten, Completed or Mastered
- **Romhack of the Month**: if you don't have the hack yet but you do have the game it's built on, **A** takes you to the RetroAchievements romhack tool to make it. Once you've made it, **A** plays it
- **On the second screen**: a **Club** tab with each game's rating out of 10, about how long it takes to beat, how many club members beat or mastered it. Tap a game or press **A** and it does what **A** does on the dock, with the game opening on the main screen. If a game is already running, it asks before switching
- Each game shows when the next one starts, when voting opens, or that voting is open and when it closes. Game of the Week changes every Sunday
- A special event, like the Christmas Special, shows once its game starts
- Opening the club gets the latest list (at most once every 15 minutes), and the last one still shows when you're offline

## Second screen (dual-screen handhelds like the AYN Thor)

On a device with two screens, JoeyOS puts its own app on the other screen. Only a screen built into the handheld counts: AR glasses, a TV or a monitor you plug in are left to Android, which shows your handheld's screen on them. Turn it on or off in **Settings → Appearance → Second screen**, where you can also choose which screen games open on. Below that you can give it its own wallpaper: Plain (the default), any of the top screen's wallpapers, or your own image.

It's touch first, and it takes the controller only when your device sends it there (on the Thor, use its setting to lock controls to the top screen, the bottom screen, or whichever one you tap). The bottom screen's back arrow steps back inside it.

Tabs:
- **Apps**: every app on your device, to open on that screen
- **Club** (if Play Retro Games Club is on for the Bottom screen): see above
- **Achievements** (when logged in to RetroAchievements): your points, what you're playing, recent awards, "Almost there", awards by year, your Want to Play list, your fastest beats (your time to beat each game next to how long most players take), and a search of every game on RetroAchievements. Tap any game for its achievements, or a total (beaten this year, beaten all-time, completed) for its list
- **Now playing** (while a game runs): the achievements of the game RetroAchievements sees you playing, with its live status, session and play time, how long most players take to beat it (and your own time once you have), a Show button (all, locked, earned, missable, to beat, leaderboards) and a Sort button (including Rarest), an "Unlocked!" banner, and tips from each achievement's comments. Under the live status are your last few status lines. **Leaderboards** shows your rank and score beside the top score. **Hunt this** on an achievement pins it to the top of the list with a tip (up to 3), and it unpins once you earn it. Each achievement shows how far into the game it's usually earned, and a RARE tag when fewer than 5% of players have it. Tap the game's icon for its box art, title screen and a screenshot, and how many players have beaten it. A game with subsets (extra achievement sets) has a **Subsets** row: pick one to see its achievements, and **Main game** or **B** to go back. An unlock in any of its sets gets the "Unlocked!" banner
- **Guide** (while a game runs): see below
- **Settings**: which tab shows while you're browsing JoeyOS (Apps or Achievements), whether a game opens on Now playing or the Guide, whether your game's video opens straight away and plays in YouTube or the guide browser, Count achievements, the Club tab, hiding achievement spoilers (shared with the main screen), dimming the screen after a set idle time while a game is running (off unless you turn it on), whether a guide's bars hide until you tap the page (Tap to show) or always show, and how long the session summary stays up after a game (Off, 10, 20 or 30 seconds)

**Back to a game from Recents**: JoeyOS knows a game is running when it starts it. If you leave a game with Home and go back to it from Recents, or start a game inside the emulator, switch on **JoeyOS screens** in Android's Accessibility settings and the second screen still shows Now playing and the Guide. JoeyOS offers to take you there on first launch, and it's in Settings › Appearance › Second screen. It only notices which app is in front.

**Session summary**: when you finish a game (after at least a minute), a card shows your time played, achievements and points earned, leaderboard scores, and whether you beat or mastered it. Tap it to close it sooner.

The Achievements and Now playing tabs only appear when you're logged in to RetroAchievements. "Completed" is for games finished in casual (softcore) mode, "Mastered" for hardcore.

### Guides
Nothing downloads until you choose it. Guides are saved in **Internal storage › JoeyOS › guides**, manuals in **Internal storage › JoeyOS › manuals**, and JoeyOS remembers which guide you picked for each game and where you were in it.

<table>
<tr>
<td width="50%" align="center"><b>Guide browser</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/guide-browser.jpg" width="100%" alt="A walkthrough page on IGN in the guide browser, with the Save this guide button"></td>
<td width="50%" align="center"><b>Saved for offline</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/guide-saved.jpg" width="100%" alt="The same walkthrough saved, read offline"></td>
</tr>
<tr>
<td width="50%" align="center"><b>GameFAQs text guide</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/guide-text.jpg" width="100%" alt="A GameFAQs text guide, reflowed to fit the screen"></td>
<td width="50%" align="center"><b>Reading settings</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/reading-settings.jpg" width="100%" alt="Reading settings: text size, Dark, Light or Sepia, wrap lines and reflow"></td>
</tr>
<tr>
<td width="50%" align="center"><b>Your video</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/guide-video.jpg" width="100%" alt="A walkthrough video playing in the guide browser"></td>
<td width="50%" align="center"><b>Manual</b><br><img src="https://raw.githubusercontent.com/JoeysRetroHandhelds/JoeyOS/master/docs/images/manual.jpg" width="100%" alt="A game manual, open on its map page"></td>
</tr>
</table>

- **Find**: searches GameFAQs, IGN and others for the game in the guide browser, which runs on Firefox's engine (GeckoView) with uBlock Origin blocking ads. On a guide page, **Save this guide** keeps the page and its pictures to read offline. A saved page says where it came from (Saved web page · IGN), opens where you left off, and has **Reader view** and **Find**. Follow a link to the next chapter from a saved page and that chapter saves itself too
- **GameFAQs archive**: download the text walkthrough for the game and read it offline, with text size, wrap, reflow (on by default, so old FAQs fit the screen while maps and tables stay as they are), Dark/Light/Sepia, Find and Contents
- **RetroAchievements guide**: when the game has one, it's in the list. Save it to read offline
- **Your video**: **A YouTube video** opens YouTube on the game's walkthroughs (your YouTube app, including ReVanced, or the guide browser). In the app, tap Share on a video and choose JoeyOS; in the guide browser, tap **Use this video**. It becomes that game's video and plays in YouTube or in the guide browser (ads blocked, from where you stopped), which you choose in the second screen's Settings. Switch on **Open the game's video straight away** to have the Guide open it directly
- **Manual**: the game's printed manual, scanned, as a PDF. **Download the manual** gets it from ScreenScraper (no account needed). Manuals ES-DE has already downloaded, and a PDF next to the ROM, show up on their own. **A manual on the web** finds one anywhere else: tap its PDF to keep it. In a manual: pinch or double-tap to zoom, or use − / +, and tap **Page X of N** to jump to a page. With a controller, L3 / R3 zoom out and in, and the sticks' left / right move across a zoomed page
- **Which game?** Games started from Recently Played are known straight away. For a game started inside ARMSX3, Eden, Peanuts Native, Vita3K, XenDroid or GameHub, the Guide finds it from the emulator's own records; with RetroAchievements it uses what RetroAchievements reports; otherwise type the name or pick it from the emulator's recent games
- With a controller: the D-pad scrolls when there's nothing to move to, L2 / R2 go a page and the sticks scroll smoothly
- **Bars**: with **Tap to show** (the second screen's Settings), a guide fills the screen and a tap on the page brings back the tabs and the guide's own bar (Find, Contents, Reader view, reading settings). Tap again to hide them

## Credits
- Game manuals: [ScreenScraper](https://www.screenscraper.fr)
- Dock system icons: RetroArch's menu themes ([libretro/retroarch-assets](https://github.com/libretro/retroarch-assets)), CC BY 4.0
- Guide browser: [GeckoView](https://mozilla.github.io/geckoview/) by Mozilla (MPL 2.0) with [uBlock Origin](https://github.com/gorhill/uBlock) (GPL 3.0). Their licences are in [licences](licences)
