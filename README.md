# music-to-lyric-video

A Claude Code skill that turns a song into a lyric video. Every word appears when it is sung, and the art comes from what the song means.

All the art is drawn with code. No image or video generator is used unless you ask for one.

![An engraved pair of eyes shooting red lightning while torn-paper words land one by one](docs/images/style-grabado.webp)

> I'm a musician who always wanted lyric videos for my own projects, but never had the time or found it simple enough. So I built this with Claude. [Read the full story](docs/why.md).

## What it does

1. Takes an MP3, a WAV or a YouTube link. Lyrics are optional.
2. Isolates the voice, detects the lyrics, compares them with the published ones on lrclib.net and times every word.
3. Stops so you can approve the lyrics, then pick a style and a visual idea.
4. Draws and animates the video in one of five styles.
5. Exports an MP4 with your signature and author metadata.
6. Prepares the YouTube title, description, tags, subtitles and thumbnail. It uploads only if you ask.

## One line, five styles

The same moment of "Chicago" by Morfema, drawn five ways. The clips are silent.

| | |
|---|---|
| **Bedoy** (default)<br>Flat figures, light and spinning letters<br>![Bedoy style](docs/images/style-bedoy.webp) | **Cine 3D**<br>Night places with real light; words made of neon<br>![Cine 3D style](docs/images/style-cine-3d.webp) |
| **Pintura**<br>Thick oil brushstrokes; painted words<br>![Pintura style](docs/images/style-pintura.webp) | **Grabado**<br>Ink, torn paper and cut-out words<br>![Grabado style](docs/images/style-grabado.webp) |
| **Tipografía**<br>No drawings: words fill the frame<br>![Tipografía style](docs/images/style-tipografia.webp) | |

Bedoy works in 1920×1080 and 1080×1920. The other four are made for 1920×1080.

The `sample` command exports the same excerpt of your song in several styles, so you can compare before choosing. See [`references/styles.md`](references/styles.md) (in Spanish).

## Gallery

Instrumental moments from videos made with the skill:

| | |
|---|---|
| **Continuous canvas** · "Al Pasar"<br>![Two figures of light dancing in front of a sunset](docs/images/bedoy-canvas.webp) | **Night neon** · "Las Luces de Esta Ciudad"<br>![A neon city map set like a dinner table](docs/images/bedoy-neon.webp) |
| **Cut paper** · "Cielos Que Lloran"<br>![A paper boat crossing a storm](docs/images/bedoy-paper.webp) | **Two souls in a crowd** · "Llama Gemela"<br>![An orange and a teal figure glowing in a crowd](docs/images/bedoy-souls.webp) |
| **Road scenes, Cine 3D** · "Canciones de Carretera"<br>![An empty car seat, then lightning over a desert](docs/images/cine-3d-road.webp) | **Own palette, Grabado** · "Dig It"<br>![An engraved rabbit with spiral eyes](docs/images/grabado-green.webp) |

And some frames:

| | | |
|---|---|---|
| ![Spiral eye](docs/images/still-spiral.jpg) | ![Torn lips over a city](docs/images/still-lips.jpg) | ![Red and blue roses](docs/images/still-roses.jpg) |
| ![Burning cards on a road](docs/images/still-cards.jpg) | ![Lightning, cards and a wolf](docs/images/still-storm.jpg) | ![A wolf on the road](docs/images/still-wolf.jpg) |

"Chicago" and "Al Pasar" are by Morfema. The other songs are by División Minúscula, Insite, Odisseo, Kar Accidents and Bring Me The Horizon: those videos are fan-made, not official, and imply no endorsement by the artists.

## Requirements

- macOS on Apple Silicon
- [Claude Code](https://claude.com/claude-code)
- `uv`, `ffmpeg` and Node 22
- `yt-dlp`, only for YouTube links
- The `hyperframes` skill: `npx hyperframes skills update`

No MCP server is required.

## Install

```bash
brew install uv ffmpeg yt-dlp node@22
git clone git@github.com:cbedoy/music-to-lyric-video.git
mkdir -p ~/.claude/skills
ln -s "$PWD/music-to-lyric-video" ~/.claude/skills/music-to-lyric-video
music-to-lyric-video/scripts/music-to-lyric-video setup        # lists the downloads, about 2.5 GB
music-to-lyric-video/scripts/music-to-lyric-video setup --yes  # downloads them
```

## Use

Open a new Claude Code session and ask:

> Make a lyric video for this song: `/path/to/song.mp3`

The skill's instructions and command output are in Spanish. Claude can still talk to you in your language.

Songs, lyrics and videos are stored in `~/ai/music-to-video/`, outside this repository.

## Make it yours

Edit [`signature.json`](signature.json) before your first video. It holds the on-screen signature, the author's name and links written into each MP4, and the credit line for the YouTube description. **It ships with the original author's details.**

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
- [`SKILL.md`](SKILL.md) and [`references/`](references/): the instructions Claude follows, in Spanish

## Tests

```bash
scripts/music-to-lyric-video test
```

## License

The code in this repository is under the [MIT License](LICENSE). Third-party tools keep their own licenses, and GSAP's is not open source: see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

The MIT License does not cover music or lyrics, including the lyrics visible in the examples. They belong to their owners, and publishing a video that uses them may need permission or lead to a copyright claim. You are also responsible for following the terms of any site you download from.
