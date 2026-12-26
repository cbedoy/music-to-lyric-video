# music-to-lyric-video

A Claude Code skill that turns a song into a lyric video. Every word appears when it is sung, and the art comes from what the song means.

**[See it in motion](https://music-to-lyric-video.vercel.app)**

All the art is drawn with code. No image or video generator is used unless you ask for one.

![Red lips on a station split-flap board; each letter of the lyrics flips into place](site/images/style-propio.webp)

> I'm a musician who always wanted lyric videos for my own projects, but never had the time or found it simple enough. So I built this with Claude. [Read the full story](docs/why.md).

## What it does

1. Takes an MP3, a WAV or a YouTube link. Lyrics are optional.
2. Isolates the voice, detects the lyrics, compares them with the published ones on lrclib.net and times every word.
3. Stops so you can approve the lyrics, then shows you three looks designed for that song, as still images, so you can pick one.
4. Draws and animates the video in the look you picked. No earlier song has it.
5. Exports an MP4 with your signature and author metadata.
6. Prepares the YouTube title, description, tags, subtitles and thumbnail. It uploads only if you ask.

## A new look for every song

The first videos looked alike because they all came from the same few styles. Now each song gets its own art: what it is made of, how it is arranged, how the letters behave, its light and its camera.

"Chicago" by Morfema is about someone who stays while the other person leaves for another city. Two looks the skill can propose for it, same song and same method:

![Two proposals for one song: an X-ray with a city inside the lungs, and a station split-flap board that draws smoke, lips and a train](site/images/unique-art/chicago-proposals.jpg)

The skill compares each proposal with your earlier songs and refuses one that repeats the same material, or three other traits. You always see the pictures before anything is animated.

Before changing the skill we tried the idea on five songs, with still frames:

[![Fifteen frames in five rows: magnetic liquid, knitted wool, a nautical chart, concrete and a packaged toy](site/images/unique-art/sheet.jpg)](docs/unique-art.md)

Top to bottom: "Vicio" by Camilo Séptimo, "Nostalgia" by Technicolor Fabrics, "Náufrago" by Siddhartha, "Animals" by Architects and "Popular Monster" by Falling In Reverse. Fan-made images, not official, with no endorsement by the artists. [Read the study](docs/unique-art.md).

## Five ready-made styles

You can still ask for one by name, and the skill may suggest one when it is exactly what the song needs.

The same moment of "Chicago" by Morfema, drawn five ways. The clips are silent.

| | |
|---|---|
| **Bedoy**<br>Flat figures, light and spinning letters<br>![Bedoy style](site/images/style-bedoy.webp) | **Cine 3D**<br>Night places with real light; words made of neon<br>![Cine 3D style](site/images/style-cine-3d.webp) |
| **Pintura**<br>Thick oil brushstrokes; painted words<br>![Pintura style](site/images/style-pintura.webp) | **Grabado**<br>Ink, torn paper and cut-out words<br>![Grabado style](site/images/style-grabado.webp) |
| **Tipografía**<br>No drawings: words fill the frame<br>![Tipografía style](site/images/style-tipografia.webp) | |

### Portrait too

Every look works in 1920×1080 and in 1080×1920, for Shorts, Reels and TikTok. Portrait is composed again, not cropped: the camera, the drawing and the rows of the lyrics change, and the area the apps cover with their buttons stays free. Ask Claude for "a vertical version too".

![Four portrait frames of "Chicago", in Grabado, Cine 3D, Pintura and Tipografía](site/images/portrait.webp)

The `sample` command exports the same excerpt of your song in several styles, so you can compare before choosing. See [`references/styles.md`](references/styles.md) (in Spanish).

## Gallery

Moments from videos made with the skill:

<!-- evidence:start -->
| | |
|---|---|
| **Chicago** · Morfema<br>Grabado, ink and torn paper<br>[![An engraved pair of eyes shooting red lightning while torn-paper words land](site/images/style-grabado.webp)](https://youtu.be/ZUta937qgGI) | **Canciones de Carretera** · Kar Accidents<br>Cine 3D, road scenes<br>![An empty car seat, then lightning over a desert](site/images/cine-3d-road.webp) |
| **Dig It** · Bring Me The Horizon<br>Grabado, its own palette<br>![An engraved rabbit with spiral eyes](site/images/grabado-green.webp) | **Al Pasar** · Morfema<br>Bedoy, continuous canvas<br>[![Two figures of light dancing in front of a sunset](site/images/bedoy-canvas.webp)](https://youtu.be/GjRcwkwlmYs) |
| **Las Luces de Esta Ciudad** · División Minúscula<br>Bedoy, night neon<br>[![A neon city map set like a dinner table](site/images/bedoy-neon.webp)](https://youtu.be/QO12K-Ap840) | **Cielos Que Lloran** · Insite<br>Bedoy, cut paper<br>[![A paper boat crossing a storm](site/images/bedoy-paper.webp)](https://youtu.be/IVMH34GN_Kk) |
| **Llama Gemela** · Odisseo<br>Bedoy, figures of light<br>[![An orange and a teal figure glowing in a crowd](site/images/bedoy-souls.webp)](https://youtu.be/2TWing5c68U) |  |

The previews are silent. The videos for songs by Bring Me The Horizon, División Minúscula, Insite, Kar Accidents and Odisseo are fan-made, not official, and imply no endorsement by the artists.
<!-- evidence:end -->

And some frames:

| | | |
|---|---|---|
| ![Spiral eye](site/images/still-spiral.jpg) | ![Torn lips over a city](site/images/still-lips.jpg) | ![Red and blue roses](site/images/still-roses.jpg) |
| ![Burning cards on a road](site/images/still-cards.jpg) | ![Lightning, cards and a wolf](site/images/still-storm.jpg) | ![A wolf on the road](site/images/still-wolf.jpg) |

The first three frames are from "Chicago" by Morfema. The last three are from "Canciones de Carretera" by Kar Accidents.

## Requirements

- macOS on Apple Silicon
- [Claude Code](https://claude.com/claude-code)
- `uv`, `ffmpeg` and Node 22
- `yt-dlp`, only for YouTube links
- The `hyperframes` skill: `npx hyperframes skills update`

No MCP server is required.

## Install

First, the tools:

```bash
brew install uv ffmpeg yt-dlp node@22
npx hyperframes skills update
```

Then, inside Claude Code:

```text
/plugin marketplace add cbedoy/music-to-lyric-video
/plugin install music-to-lyric-video@bedoy
```

On your first song, Claude lists what it needs to download, about 2.5 GB, and waits for your yes.

To work on the skill itself, clone the repository and link it: `ln -s "$PWD/music-to-lyric-video" ~/.claude/skills/music-to-lyric-video`.

## Use

Open a new Claude Code session and ask:

> Make a lyric video for this song: `/path/to/song.mp3`

The skill's instructions and command output are in Spanish. Claude can still talk to you in your language.

Songs, lyrics and videos are stored in `~/ai/music-to-video/`, outside this repository.

## Make it yours

The first time, Claude asks for your signature and saves it in `~/.config/music-to-lyric-video/signature.json`. It holds the on-screen text, the author's name and links written into each MP4, and the credit line for YouTube. Use [`signature.json`](signature.json) as the format. **If you clone the repository instead of installing the plugin, create that file first: the copy here has the original author's details.**

Your videos also carry a small credit to the skill's author, "Skill made by Bedoy 🌶️ 🇲🇽", next to your signature. The MP4 details and the YouTube description credit the skill too. Please keep it.

## Privacy

Voice separation and lyric detection run on your computer. The skill does not upload the audio unless you publish the video.

| Service | What it receives | When |
|---|---|---|
| Claude (Anthropic) | Lyrics, project files and preview frames | While you work with the skill |
| lrclib.net | Artist and title | Looking up published lyrics |
| YouTube | The link, or your video and its details | Downloading a song, or uploading if you ask |
| jsDelivr | A request for the GSAP file | Previewing or rendering |
| Higgsfield (optional, paid) | Your image prompts | Only if you ask for AI images and accept the cost |

Installing also downloads packages and models from Homebrew, PyPI, npm, Hugging Face and OpenAI.

## Built with

[Whisper](https://github.com/openai/whisper), [stable-ts](https://github.com/jianfch/stable-ts), [Demucs](https://github.com/adefossez/demucs), [PyTorch](https://pytorch.org), [HyperFrames](https://github.com/heygen-com/hyperframes), [GSAP](https://gsap.com), [FFmpeg](https://ffmpeg.org), [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [LRCLIB](https://lrclib.net).

The code was written with Claude and directed by Carlos Cervantes Bedoy.

## Documentation

- [Why this skill exists](docs/why.md): the story, the principles and what it is not
- [How it works](docs/how-it-works.md): from the song to the finished file, and known limits
- [Unique art](docs/unique-art.md): how each song gets its own look, and the study behind it
- [`SKILL.md`](SKILL.md) and [`references/`](references/): the instructions Claude follows, in Spanish

## Tests

```bash
scripts/music-to-lyric-video test
```

## License

The code in this repository is under the [MIT License](LICENSE). Third-party tools keep their own licenses, and GSAP's is not open source: see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

The MIT License does not cover music or lyrics, including the lyrics visible in the examples. They belong to their owners, and publishing a video that uses them may need permission or lead to a copyright claim. You are also responsible for following the terms of any site you download from.
