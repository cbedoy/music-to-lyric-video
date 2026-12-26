# Unique art

Every song gets a look of its own. This page explains how, and the study that led to it.

## How it works now

1. Claude reads the approved lyrics and asks what happens to the person singing, and what thing in the world does the same. That thing becomes the material.
2. It writes three proposals. Each one describes its material, layout, lettering, palette, light, camera and movement.
3. The skill compares each one with your other songs, with the other proposals and with the examples on this page. It refuses a look with the same material, or with three traits in common.
4. You see still images of the three, side by side, and choose.
5. The video starts from the code that drew those images.

The five ready-made styles are still there if you ask for one, or when one is exactly what the song needs.

## The first song through the new process

"Chicago" by Morfema: someone stays behind while the other person leaves for another city. Two proposals, drawn with the skill's own commands:

![An X-ray with a city growing inside the lungs, above a station split-flap board showing smoke, lips and a train](../site/images/unique-art/chicago-proposals.jpg)

- **X-ray.** The smoke they breathed in has the shape of a city. The words are lead markers on the film. [Code](../examples/radiografia-chicago/)
- **Station board.** The board announces the other person's departure, and also draws what the one waiting feels. Each letter flips into place when it is sung. [Code](../examples/tablero-chicago/)

The board was exported as a 12-second sample, with sound and timed words:

![Red lips on the split-flap board while the words flip into place](../site/images/style-propio.webp)

The same code draws the portrait version:

![Three portrait frames of the station board](../site/images/unique-art/chicago-portrait.jpg)

## The study: could each song bring its own art?

After several videos, they began to look alike, even when the songs had nothing in common.

### Why the videos looked alike

- The three ideas offered for each song had to come from the same five styles.
- Four of those styles bring an engine with a fixed set of scenes and one way of lettering.
- Most frames shared one layout: a block of big words and one picture behind it.
- The skill avoided repeating a *world*, but never compared material, layout, palette, light or lettering with earlier videos.

### The test

Five songs, five looks written from scratch, three frames each. None uses the existing styles. Each look starts from an idea about the song, and that idea decides the material and what the letters are made of.

![Fifteen frames in five rows, one row per song](../site/images/unique-art/sheet.jpg)

| Song | Idea | Material | How the letters behave | Color and camera |
|---|---|---|---|---|
| **Vicio** · Camilo Séptimo | Wanting something that pulls you | Black magnetic liquid | They rise as spikes toward the magnet | Pink, black and acid green; a studio macro |
| **Nostalgia** · Technicolor Fabrics | A memory that comes undone | Knitted wool | They are knitted, and unravel | Mustard, brick, green; flat, from the front |
| **Náufrago** · Siddhartha | Being the island where you are stranded | Nautical chart | They follow the currents and the whirlpool | Sea blue, sand, magenta; from above |
| **Animals** · Architects | A crowd walking in circles toward a hole | Concrete and long shadows | They are buildings with people around them | Bone and cold gray; an aerial shot |
| **Popular Monster** · Falling In Reverse | Being sold as the monster others describe | A toy in its package | They are the logo, or written on fogged plastic from inside | Orange, violet, teal; a store shelf |

#### Vicio

| | | |
|---|---|---|
| ![Black spikes rising toward a green ball](../site/images/unique-art/vicio-1.jpg) | ![A spiked black flower closing around the ball](../site/images/unique-art/vicio-2.jpg) | ![The word VICIO made of black spikes](../site/images/unique-art/vicio-3.jpg) |

#### Nostalgia

| | | |
|---|---|---|
| ![Two knitted people having coffee](../site/images/unique-art/nostalgia-1.jpg) | ![The second person has unraveled into loose yarn](../site/images/unique-art/nostalgia-2.jpg) | ![The knitted word NOSTALGIA coming undone](../site/images/unique-art/nostalgia-3.jpg) |

#### Náufrago

| | | |
|---|---|---|
| ![A chart of an island shaped like a floating person](../site/images/unique-art/naufrago-1.jpg) | ![A lighthouse in the chest of the island](../site/images/unique-art/naufrago-2.jpg) | ![The island pulled into a whirlpool](../site/images/unique-art/naufrago-3.jpg) |

#### Animals

| | | |
|---|---|---|
| ![A crowd inside a concrete spiral seen from above](../site/images/unique-art/animals-1.jpg) | ![The spiral in the haze, near ground level](../site/images/unique-art/animals-2.jpg) | ![The word ANIMALS as concrete buildings](../site/images/unique-art/animals-3.jpg) |

#### Popular Monster

| | | |
|---|---|---|
| ![A toy monster in its package](../site/images/unique-art/monster-1.jpg) | ![A shelf full of monsters with one broken, empty package](../site/images/unique-art/monster-2.jpg) | ![The monster behind the plastic, with MONSTER written backwards in the fog](../site/images/unique-art/monster-3.jpg) |

### What we learned

- Choosing the material from the song's idea changes more than changing colors or fonts.
- Lettering made of the same material as the picture is what most separates one video from another.
- Every look had to be corrected after seeing it. A look needs still frames, and approval, before anyone animates it.

### What is still untested

The five looks of the study are frames, not videos. No full song has been exported with its own art yet: the longest test is the 12-second sample above. The three 3D looks (liquid, concrete and toy) are likely to be the slowest to export.

## The code

Each look of the study is one page in [`examples/arte-propio/`](../examples/arte-propio/). To take a frame (0, 1 or 2) with Google Chrome:

```bash
bash examples/arte-propio/foto.sh naufrago 0 naufrago.png
```

## About the songs

The images show song titles only, no lyrics. The ideas are our own readings, not statements by the artists. For background we read about [Vicio](https://revesonline.com/?p=36921), [Nostalgia](https://www.chilango.com/que-hacer/musica/technicolor-fabrics-mood-nostalgico-nueva-rola/), [Náufrago](https://lyricfluent.com/lyrics/siddhartha_naufrago_english), [Animals](https://en.wikipedia.org/wiki/Animals_(Architects_song)) and [Popular Monster](https://en.wikipedia.org/wiki/Popular_Monster_(song)). The images are fan-made, not official, and imply no endorsement by the artists.
