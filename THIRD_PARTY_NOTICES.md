# Third-party notices

The [MIT License](LICENSE) covers only the code in this repository. The tools below are not included here: you install them, or the skill downloads them, and each keeps its own license.

Licenses were checked on 2026-12-26 against package metadata and project pages. Check them again before you redistribute anything.

## Software

| Component | Used for | License |
|---|---|---|
| [Whisper](https://github.com/openai/whisper) | Lyric detection | MIT, © OpenAI |
| [stable-ts](https://github.com/jianfch/stable-ts) | Word timing | MIT |
| [Demucs](https://github.com/adefossez/demucs) | Voice separation | MIT, © Meta Platforms, Inc. and affiliates |
| [PyTorch](https://github.com/pytorch/pytorch) | Running the models | BSD-3-Clause and others |
| [torchaudio](https://github.com/pytorch/audio) | Audio for the models | BSD |
| [NumPy](https://github.com/numpy/numpy) | Audio analysis | BSD-3-Clause and others |
| [soundfile](https://github.com/bastibe/python-soundfile) | Reading audio | BSD-3-Clause |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Rendering HTML to video | Apache-2.0 |
| [GSAP](https://gsap.com) | Animation | [Standard "no charge" license](https://gsap.com/standard-license), © GreenSock, owned by Webflow |
| [FFmpeg](https://ffmpeg.org) | Audio and video processing | GPL-3.0-or-later (Homebrew build) |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | YouTube downloads | Unlicense |
| [uv](https://github.com/astral-sh/uv) | Python environment | Apache-2.0 or MIT |
| [Node.js](https://github.com/nodejs/node) | Running HyperFrames | MIT |
| [pytest](https://github.com/pytest-dev/pytest) | Tests | MIT |

The exact Python packages, including indirect dependencies, are in [`uv.lock`](uv.lock).

### GSAP

GSAP is free to use, including commercially, but it is **not open source**. Its license prohibits using it in tools that let people build visual animations without code in competition with Webflow. Read the license before you build a visual editor on top of this project.

### FFmpeg

The skill runs FFmpeg as a separate program and does not include it. If you distribute FFmpeg with your own product, its GPL terms apply to that copy.

## Models

| Model | License |
|---|---|
| Whisper `large-v3-turbo` | MIT, according to the Whisper project |
| [HTDemucs](https://huggingface.co/adefossez/HTDemucs) | Not stated on its model page; the Demucs code is MIT |

## Fonts

Typefaces come with HyperFrames and keep their own licenses.

## Services

Claude, LRCLIB, YouTube, jsDelivr and the optional Higgsfield are separate services with their own terms.

## Trademarks

Product names belong to their owners. This project is not affiliated with or endorsed by any of them.
