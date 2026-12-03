"""Keeps the Hugging Face Space online. GitHub runs this every 15 minutes (.github/workflows/keep-space-up.yml).

1. Keeps the Space on the hardware in WANT_HARDWARE (default "zero-a10g" = ZeroGPU).
   Paid GPUs (L4, T4) have to be reserved, and when Hugging Face has none free the Space stops with
   "Scheduling failure: not enough hardware capacity" (outages on Nov 30, Dec 2 and Dec 3, 2026).
   On ZeroGPU the Space itself runs on an ordinary CPU machine and borrows a GPU only while it writes a
   handout, so it does not go down that way. The trade-off is a daily GPU limit per visitor
   (about 2 minutes for guests, 5 for signed-in free accounts, 40 for PRO).
   Set the GitHub repository variable WANT_HARDWARE to "none" to stop this script from changing the hardware.
2. Restarts the Space if it has crashed, or if Hugging Face paused it. (Hugging Face pauses a paid Space
   by itself when it fails, and a paused Space never wakes up for visitors.) To take the site offline on
   purpose, disable this workflow first (GitHub → Actions → Keep the model Space running → Disable).
A sleeping Space is normal (it wakes when someone opens the website), so it is left alone.

Needs the GitHub secret HF_TOKEN: a Hugging Face token with "write" access.
"""
import os
import sys
import time

from huggingface_hub import HfApi

SPACE = os.environ.get("SPACE_ID") or "Sabrinaaaa/aphasia-friendly-docs"
WANT = (os.environ.get("WANT_HARDWARE") or "zero-a10g").strip()
if WANT.lower() == "none":
    WANT = ""
DOWN = {"RUNTIME_ERROR", "BUILD_ERROR", "PAUSED", "STOPPED"}
STARTING = {"BUILDING", "APP_STARTING", "RUNNING_BUILDING", "RUNNING_APP_STARTING"}

api = HfApi(token=os.environ["HF_TOKEN"])


def runtime():
    return api.get_space_runtime(SPACE)


def wait_until_started(minutes=10):
    deadline = time.time() + minutes * 60
    now = runtime().stage
    while time.time() < deadline:
        time.sleep(30)
        now = runtime().stage
        print("  now:", now)
        if now not in STARTING:
            return now
    return now


rt = runtime()
print(f"{SPACE}: {rt.stage}, hardware {rt.hardware} (requested {rt.requested_hardware})")
if rt.raw.get("errorMessage"):
    print("  error:", rt.raw["errorMessage"])

if WANT and rt.requested_hardware != WANT:
    print(f"Switching hardware to {WANT}…")
    api.request_space_hardware(SPACE, WANT)
    time.sleep(10)
    if runtime().stage in {"PAUSED", "STOPPED"}:
        api.restart_space(SPACE)
    now = wait_until_started(15)
elif rt.stage in DOWN:
    print("Down, restarting…")
    api.restart_space(SPACE)
    now = wait_until_started()
    if now in DOWN:
        # A full rebuild often works when a plain restart doesn't.
        print("Still down, doing a factory rebuild…")
        api.restart_space(SPACE, factory_reboot=True)
        now = wait_until_started(15)
else:
    sys.exit(0)

rt = runtime()
print(f"Final state: {now} (now {rt.stage}), hardware {rt.hardware} (requested {rt.requested_hardware})")
# Fails the run (GitHub then emails you) only if the Space is still down.
sys.exit(1 if now in DOWN else 0)
