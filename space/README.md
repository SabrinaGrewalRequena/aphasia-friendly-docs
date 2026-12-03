---
title: Aphasia Friendly Docs
emoji: 📄
colorFrom: pink
colorTo: yellow
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
license: apache-2.0
short_description: Fine-tuned model that writes aphasia-friendly handouts
---

# Aphasia Friendly Docs: model

This Space runs a fine-tuned **Qwen3-4B-Instruct-2507 + LoRA** model. It turns health documents into aphasia-friendly handouts in English and Spanish.

The website [aphasia-friendly-docs.vercel.app](https://aphasia-friendly-docs.vercel.app/) calls this Space's `convert` API.

- **Hardware: ZeroGPU** (free). The Space runs on an ordinary CPU machine and borrows a GPU only while a handout is being written, with a daily GPU limit per visitor (about 2 minutes for guests, 5 for signed-in free accounts). Don't switch back to a paid GPU (L4, T4): those have to be reserved, and when Hugging Face has none free the Space stops with "Scheduling failure: not enough hardware capacity" and Hugging Face pauses it (outages Nov 30, Dec 2 and Dec 3, 2026). `keep-space-up.yml` switches the hardware back to ZeroGPU by itself unless the GitHub variable `WANT_HARDWARE` says otherwise.

**Settings** (Space → Settings → Variables and secrets):

| Name | Type | What it is |
|---|---|---|
| `ADAPTER` | variable | The model repo with the LoRA adapter. Default: `Sabrinaaaa/aphasia-qwen3-4b-lora`. |
| `FEEDBACK_REPO` | variable | Private dataset where SLP reviews are saved, e.g. `Sabrinaaaa/aphasia-feedback`. It's created automatically. |
| `REVIEWER_CODE` | secret | Access code SLPs type on the website to turn on review mode. |
| `HF_TOKEN` | secret | A Hugging Face token with write access, so the Space can save reviews. |

Review saving stays off until `FEEDBACK_REPO`, `REVIEWER_CODE` and `HF_TOKEN` are all set.

**Automatic upkeep** (GitHub Actions; both need the GitHub repository secret `HF_TOKEN`, a Hugging Face token with write access):
- `deploy-space.yml` copies `space/` to this Space whenever it changes on `main`.
- `keep-space-up.yml` checks this Space every 15 minutes: it keeps it on ZeroGPU, and restarts it if it crashed or Hugging Face paused it, with a factory rebuild if a restart isn't enough. To take the Space offline on purpose, disable this workflow first, or it will be restarted.

**GPU time per handout** is worked out from the document's length (`gpu_seconds` in `app.py`) instead of a fixed 75 seconds, so guests can make more handouts a day. The log line `handout done` shows the real writing speed; if it is well above 30 tokens/sec, set the variable `TOKENS_PER_SEC` to a bit below it.

The project's code is on [GitHub](https://github.com/SabrinaGrewalRequena/aphasia-friendly-docs).

Do not paste real patient information.
