# How it works

```mermaid
flowchart TD
    A[Song: MP3, WAV or YouTube link] --> B[Separate the voice<br/>Demucs]
    B --> C[Detect the lyrics<br/>Whisper]
    C --> D[Compare with published lyrics<br/>LRCLIB]
    D --> E[Time every word<br/>stable-ts]
    E --> F{You approve<br/>the lyrics}
    F -- fix a line --> E
    F -- approved --> G[Interpret the song<br/>Claude]
    G --> H{You choose a look<br/>from still images}
    H --> I[Write the scenes<br/>Claude]
    I --> J[Look at the frames and fix]
    J --> I
    J --> K[Render to MP4<br/>HyperFrames and FFmpeg]
    K --> L[Prepare the YouTube details]
```

If you already have the lyrics, the skill skips detection and times your text.

## From song to timed words

1. **Voice.** Demucs separates the voice from the band, so the next steps hear mostly the singer.
2. **Words.** Whisper writes down what it hears.
3. **Published lyrics.** The skill searches LRCLIB by artist and title. It uses the result to correct misheard words and to place phrases that landed in the wrong spot. If there is nothing published, a second listen marks where the two disagree.
4. **Timing.** stable-ts aligns the text with the voice, word by word.
5. **Checks.** The skill flags impossible timings, low-confidence words, and stretches where someone sings but there are no lyrics.
6. **Approval.** `review.html` plays the song next to the lyrics. Any later change to the text needs approval again.

The result is `lyrics.json`, the only source of timing for the video. To correct a phrase by hand, use `move`; the correction survives the next alignment. The format is in [`lyrics-format.md`](../references/lyrics-format.md).

## From words to pictures

The skill fills in `interpretation.md` for each song: theme, speaker, emotion by section, concrete images, the turn at the end, and what not to show. The three proposals come from there.

Each proposal is a look designed for that song. It lives in its own folder, `bocetos/NAME/`:

- `arte.json` describes it: idea, material, layout, lettering, palette, light, camera and movement.
- `mundo.js` draws it.

`sketch` reads the description, compares it with your other songs and with the other proposals, and refuses a look that repeats the same material or any three traits. Then it draws still images on the real timeline of the song. When you choose, the video starts from that same code. See [Unique art](unique-art.md).

The comparison reads words and colors. It can miss two descriptions that say the same thing with different words, so Claude also reads the list.

There are three ways to draw:

- **Own art**, the default, is one program per song. The words are part of the picture.
- **Bedoy** is drawn for each song with one of three techniques: cut paper, night neon or a continuous canvas. The lettering is a separate layer. Each word spins in, phrases stack into blocks, and the camera follows them.
- **Cine 3D, Pintura, Grabado and Tipografía** each bring an engine with its own camera, scenes and lettering. The words are part of the picture: neon, breath on glass, paint, torn paper. A song's shot list lives in `mundo.js`:

```js
const TOMAS = [                                  // shots, in seconds of the song
  { a: 0,  z: 29,   escena: "ciudad" },
  { a: 29, z: 43.2, escena: "muelle", rayos: [31.2] }
];
```

Every picture is a function of time. Second 42 always looks the same, whichever order the frames are drawn in, so a video can be corrected and exported again without surprises.

## Before you get the file

- `look` puts many moments on one sheet, so problems show before the export.
- The final MP4 gets a sheet too, to catch black or broken stretches.
- `signature.json` supplies the on-screen signature and the author data inside the file.
- `youtube` prepares the title, description, tags, subtitles and thumbnail. Uploading is a separate step that you have to ask for.

## How the gallery stays current

When a video is approved, `evidence` cuts a silent clip of up to five seconds and adds it to the site and the README. It refuses moments with visible lyrics unless the song belongs to the author. Pushing to `main` publishes [the site](https://music-to-lyric-video.vercel.app).

## Where things live

| Path | What it holds |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/` | How to interpret, draw, choose styles, format lyrics and publish |
| `scripts/lyricvideo/` | Lyrics, timing, lettering, export and YouTube code |
| `scripts/lyricvideo/estilos/` | The engines of the four extra styles |
| `site/` | The public page and its gallery, listed in `evidence.json` |
| `examples/` | The art code of three real videos in the Bedoy style, two looks for "Chicago", and the pages of the [unique art study](unique-art.md) |
| `tests/` | Automated tests |
| `~/ai/music-to-video/<song>/` | Your songs and videos, outside this repository |

## Known limits

- It runs on Apple Silicon Macs only.
- In the Bedoy style, the vertical version is drawn again by hand. Own art and the other four styles reuse the same movie.
- Own art takes more of your Claude usage than a ready-made style, because its code is written from zero.
- A supplied lyric is timed as written. It is not compared with the published one.
- The first word of a line can appear a little before it is sung. Correct it with `move`.
- YouTube upload is written and tested in code, but has not been tried yet with a real account.

## Background

The original design and plan, in Spanish, are kept as a record: [design](2026-12-24-lyric-video-design.md) and [plan](2026-12-24-lyric-video.md). The skill has changed since then.
