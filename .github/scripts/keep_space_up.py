"""Restarts the Hugging Face Space if it has crashed.

ZeroGPU Spaces sometimes stop with "Scheduling failure: not enough hardware capacity" and stay stopped
until someone restarts them. GitHub runs this every 30 minutes (.github/workflows/keep-space-up.yml).
A sleeping Space is normal (it wakes when someone opens the website), so it is left alone, and so is a
Space you paused on purpose.

Needs the GitHub secret HF_TOKEN: a Hugging Face token with "write" access.
"""
import os
import sys
import time

from huggingface_hub import HfApi

SPACE = os.environ.get("SPACE_ID", "Sabrinaaaa/aphasia-friendly-docs")
CRASHED = {"RUNTIME_ERROR", "BUILD_ERROR"}
STARTING = {"BUILDING", "APP_STARTING", "RUNNING_BUILDING", "RUNNING_APP_STARTING"}

api = HfApi(token=os.environ["HF_TOKEN"])


def stage():
    return api.get_space_runtime(SPACE).stage


def wait_until_started(minutes=10):
    deadline = time.time() + minutes * 60
    while time.time() < deadline:
        time.sleep(30)
        now = stage()
        print("  now:", now)
        if now not in STARTING:
            return now
    return stage()


now = stage()
print(f"{SPACE}: {now}")
if now not in CRASHED:
    sys.exit(0)

print("Crashed, restarting…")
api.restart_space(SPACE)
now = wait_until_started()
if now in CRASHED:
    # A full rebuild often gets a GPU when a plain restart doesn't.
    print("Still crashed, doing a factory rebuild…")
    api.restart_space(SPACE, factory_reboot=True)
    now = wait_until_started(15)

print("Final state:", now)
# Fails the run (GitHub then emails you) only if the Space is still crashed.
sys.exit(1 if now in CRASHED else 0)
