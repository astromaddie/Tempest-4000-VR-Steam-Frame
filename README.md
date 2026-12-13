# Tempest 4000 VR for Steam Frame

I adapted [Frogacuda’s OpenXR mod](https://github.com/Frogacuda/Tempest-4000-VR-Mod) to Steam Frame. It runs the Windows game under Proton Experimental ARM64. The Frame changes let the headset set the pace and request 2160 × 2160 per eye on my Frame. Use the original Steam entry to launch it.

## Build the bridge

Download the [install ZIP](https://github.com/astromaddie/Tempest-4000-VR-Steam-Frame/releases/tag/v0.1.0) and extract it on a Windows PC. You need Python 3.11 or newer, Git, Visual Studio C++ Build Tools, a Windows SDK and CMake 3.21 or newer. I ship my Frame changes and installer. The bridge is built locally. In PowerShell, run

```powershell
py -3 prepare-source.py source
cmake -S source -B source/build -A Win32
cmake --build source/build --config Release --target t4k_openxr
Copy-Item source/build/Release/t4k_openxr.dll .
Copy-Item source/tools/game_patch.py .
```

## Install on the Frame

Copy the folder, including those two files, to the Frame. Install [Tempest 4000](https://store.steampowered.com/app/688140/) through Steam and close the game. Open a terminal in the copied folder and run

```sh
bash install-tempest4000vr.sh --build . --game "$HOME/.local/share/Steam/steamapps/common/Tempest 4000"
```

Change the path for another library. Add `--check` to verify the patch without writing anything. The installer requires the Win10 executable from build 3286015 and writes a separate VR copy. I checked its SHA-256 against the copy on my Frame.

Select **Proton Experimental (ARM64)** in Compatibility. Paste the launch option printed by the installer into Steam, including `%command%`. I use 120 Hz. Try `T4K_EYE_SCALE=1.0` before that command for SteamVR’s recommended eye size.

Clear the launch option to go back to desktop play. To remove the mod, delete only `Win10/Tempest4000VR.exe`, `Win10/t4k_openxr.dll` and the `~/Games/Tempest4000VR` launcher folder. The stock executable stays in place.

## Source

The preparation script fetches [the pinned upstream revision](https://github.com/Frogacuda/Tempest-4000-VR-Mod/tree/749ee411753413fea23178d9b6d38c060463eb1e) into a new directory and applies the Frame changes. It leaves existing checkouts alone.
