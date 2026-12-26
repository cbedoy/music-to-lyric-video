# Why this skill exists

## My story

I'm a musician, and I had always wanted to make lyric videos for my own projects. I never did. It took too much time, or it was too complex.

Then I saw how much easier Claude had made this kind of work, so I decided to try it now.

Part of the inspiration came from two lyric videos by Chunk! No, Captain Chunk!, for the way the words themselves move:

- ["Restart"](https://youtu.be/o7Z7kUBJ2hY)
- ["Haters Gonna Hate"](https://youtu.be/UMqRA5zAm1w)

They are only a reference. The lettering and art in this skill are its own code.

— Carlos Cervantes Bedoy

## What it is for

A good lyric video needs three things: the right words, on time, over pictures that belong to that song. The skill aims for all three without a video editor, and without paying for generated images or footage.

## What it cares about

### The words come first

One wrong word ruins the video, and fixing it means exporting again. Singing is also harder to transcribe than speech: long notes, stacked voices, distortion.

So the skill compares what it heard with the published lyrics, points out what is still doubtful with its minute, and **will not build a video until a person approves the text**. Published lyrics can be wrong too. In one of the songs below, they had a word the singer never says. The detector had heard it right, and the person who knew the song caught it.

### Words land when they are sung

The skill times every word against the isolated voice, not against the beat or a guess. A word never needs to be on screen before the singer reaches it.

### The art has to mean something

Particles, sound waves and gradients fit any song, so they say nothing about this one. Before drawing, the skill reads the approved lyrics and writes down what happens, who is speaking, to whom, and what changes by the end. It then proposes three different videos, shows you an image of each, and you choose.

If you know what the song is about, your reading wins over the skill's.

### No two songs should look the same

The first videos were good, but together they looked like one video in different colors. Adding four more styles helped for a while, but then every video looked like one of five. So now the default is no style at all: each song gets its own material, lettering, light and camera, and the skill checks that they do not repeat an earlier video. [How we got there](unique-art.md).

### Drawn with code

Every scene is a program that answers one question: what does the picture look like at this second? That has practical results:

- **Exact timing.** Art and words share the same clock.
- **Small fixes stay small.** Change a word, a color or a shot and export again. Nothing else moves.
- **No cost per video** beyond your use of Claude.
- **It can be reused.** A scene made for one song can join a style and serve the next.

The trade-off is that it looks illustrated, painted or modeled. It does not look like filmed footage.

## Who does what

| | |
|---|---|
| **You** | Bring the song, confirm the lyrics, say what it is about, choose the look, ask for changes, approve the result |
| **Claude** | Interprets the lyrics, proposes ideas, writes the scenes and reviews the frames |
| **Speech models** | Separate the voice, detect the words and time them |
| **Ordinary code** | Lays out the words, moves the camera, renders, signs and exports |

Is it AI? Partly, and it is fair to say so. AI listens to the song and writes the code. The pictures do not come from an image generator, and the music is the original recording.

> Directed by a person, animated with code written by AI.

## What it is not

- **Not a one-click generator.** It stops twice on purpose: for the lyrics and for the idea.
- **Not a karaoke track maker.** The video keeps the original recording, voice included.
- **Not a license to use a song.** Music and lyrics belong to their owners.
- **Not able to hear the result.** It measures timing, but a person has to watch and listen before publishing.
