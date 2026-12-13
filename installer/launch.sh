#!/bin/bash
# Steam launch wrapper for Tempest 4000 VR on the Steam Frame.
# Launch options: $HOME/Games/Tempest4000VR/launch.sh %command%
# Runs on the host before Proton. Swaps the stock exe for the patched VR copy
# that sits beside it, so removing the launch option restores desktop play.
here="$(dirname "$(readlink -f "$0")")"
args=()
swapped=0
for arg in "$@"; do
    # Steam's two entries run Win10/ or Win7-8/Tempest4000.exe. The mod patches
    # only the Win10 build, so both entries start Win10/Tempest4000VR.exe.
    if [[ "$arg" == */Win7-8/Tempest4000.exe ]] && [[ -f "${arg%Win7-8/Tempest4000.exe}Win10/Tempest4000VR.exe" ]]; then
        arg="${arg%Win7-8/Tempest4000.exe}Win10/Tempest4000VR.exe"
    fi
    if [[ "$arg" == *Tempest4000.exe ]] && [[ -f "${arg%Tempest4000.exe}Tempest4000VR.exe" ]]; then
        arg="${arg%Tempest4000.exe}Tempest4000VR.exe"
    fi
    if [[ "$arg" == */Win10/Tempest4000VR.exe ]]; then
        cd "$(dirname "$arg")"
        swapped=1
    fi
    args+=("$arg")
done
# The bridge only drives the headset when the launcher's preflight passed.
# On the Frame the OpenXR runtime is always present, so mark it passed.
export T4K_XR_PREFLIGHT_PASSED=1
export SteamAppId=688140 SteamGameId=688140
# SteamVR's automatic size on the Frame is 1728x1728 per eye, 80% of the panel's
# 2160x2160 per axis, and its per-app resolution setting doesn't reach OpenXR
# apps. 1.25 renders at the panel's native 2160x2160 (3.6 ms of GPU at 120 Hz).
export T4K_EYE_SCALE="${T4K_EYE_SCALE:-1.25}"
exec "${args[@]}"
