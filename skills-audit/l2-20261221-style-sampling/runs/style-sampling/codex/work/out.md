# How tides work

**Collage Explainer · English · 60-second proposal**

At low tide, a gravel path connects Bar Harbor, Maine, to Bar Island. Hours later, seawater covers it. A pencil circle around one rock becomes the outline of Earth. When we return to the rock, a local tide table tells us what the view from space can’t.

**Setup status** — Planning files only. HyperFrames confirmed sign-in on December 21, 2026, but the account lacked the Pro access required to pull the style template. The official kit has not been downloaded or initialized. No footage, narration, stills or video were generated.

## Template structure

The installed `style-sampling` guide and its `references/remix.md` describe this layout. It is a reference for the pending download. The series focuses on U.S. policy and history, so this draft uses a U.S. national park crossing as the starting point for the science. Series fit, shot components and pacing still need review against the actual kit.

```text
templates/collage-explainer/
├── CHANNEL.md                      Identity, titles, captions and rights
└── series/american-policy/
    ├── TEMPLATE.md                 Episode structure, scope and timing
    ├── REMIX.md                    Series workflow and checks
    ├── voice.md                    Narration
    ├── frame.md                    Framing
    ├── editing.md                  Cuts and graphics
    ├── footage.md                  Sourcing
    ├── sound.md                    Music and effects
    └── kit/
        ├── README.md               Setup and tool instructions
        └── …                       Starter project, tools and assets
```

## Scene plan

One chapter, **The uneven pull**, sits between a short opening and the return to Maine. Times are estimates for an English read. The paper cutouts, pencil marks and sound cues are original proposals. [The shot-by-shot outline](STORYBOARD.md) carries the narration, on-screen reading times and sound direction.

| Time      | Scene                 | Question or idea                  | Picture and edit                                                                                             |
| --------- | --------------------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 0:00–0:07 | 1. The missing path   | How can a walking path disappear? | Cut from gravel to seawater. A pencil circle holds the same rock in both views.                              |
| 0:07–0:10 | 2. How tides work     | What moved the water?             | Rip the tide line open to reveal the title. The circle becomes Earth.                                        |
| 0:10–0:19 | 3. Three pulls        | Gravity varies with distance.     | Draw three arrows toward the Moon. The near one is longest, the far one shortest.                            |
| 0:19–0:28 | 4. The far side       | Why does the far side bulge too?  | Subtract the center’s pull. The far side lags behind, leaving two outward arrows relative to Earth’s center. |
| 0:28–0:37 | 5. Two highs          | Many coasts see two highs a day.  | Turn a red dot through both bulges on a globe labeled “Simplified model”.                                    |
| 0:37–0:45 | 6. The Sun joins in   | The Sun changes the tidal range.  | Align Sun, Earth and Moon. Open a bracket between the high and low marks.                                    |
| 0:45–0:51 | 7. Back to the harbor | Every coast has its own timing.   | Match the red dot to Bar Harbor and lift a flap to expose the seafloor.                                      |
| 0:51–0:58 | 8. The return trip    | When did the tide turn?           | Stamp the June 1, 2025 predictions over the opening views. Low at 9:51 AM, then high at 4:06 PM.             |
| 0:58–1:00 | 9. Before you walk    | Check local tide times            | Hold on the boulder as the last wave recedes.                                                                |

## Sources

- **Scenes 1, 8 and 9.** The National Park Service describes [the gravel crossing to Bar Island](https://www.nps.gov/thingstodo/hike-bar-island-trail.htm) and warns that the ocean covers it as the tide rises.
- **Scenes 3 and 4.** [OpenStax, University Physics, §13.6](https://openstax.org/books/university-physics-volume-1/pages/13-6-tidal-forces) explains the difference between lunar acceleration at each location and at Earth’s center. All three original arrows must point toward the Moon. Only the relative arrows point apart.
- **Scenes 5–7.** [NASA, Tides](https://science.nasa.gov/moon/tides/) explains the two-bulge model, the Sun’s contribution and how coastlines and ocean depth affect local tides. The model illustrates the forces. It cannot predict a particular harbor’s timetable.
- **Scene 8.** NOAA identifies [station 8413320 as Bar Harbor, Maine](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/8413320.json). Its [June 1, 2025 prediction table](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=TidesStudy&begin_date=20250601&end_date=20250601&datum=MLLW&station=8413320&time_zone=lst_ldt&units=english&interval=hilo&format=json) places the morning low and following high at the local times shown above. These historical predictions give no safe crossing window for today.

## Files created

| Project file                   | Contents                                                                                                             |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| [STORYBOARD.md](STORYBOARD.md) | Editable text outline for nine shots with estimated timing, narration and audio cues. Each shot is marked `outline`. |
| [out.md](out.md)               | This setup report, documented template layout, scene plan, sources and inventory.                                    |

Once template access is available, recheck sign-in, pull the verified `collage-explainer` package in this directory and read its series instructions before mapping these shots to the kit. Keep the original template unchanged. Stop before rendering.
