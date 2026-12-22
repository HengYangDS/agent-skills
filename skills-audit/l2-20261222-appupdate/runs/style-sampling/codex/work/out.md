# How Tides Work

**Collage Explainer · English · 60-second outline · Bar Harbor, Maine**

At low tide, a gravel path connects Bar Harbor to Bar Island. Hours later, water covers the crossing. What brings the ocean back, and why does tomorrow’s low tide come almost an hour later?

The [scene plan](#scene-plan) and [source data](bar-harbor.csv) are ready for editing. **Official template setup is blocked.** HyperFrames verified the sign-in, but the account lacks the Pro access required for style templates. No template was pulled, no kit was run and no video was rendered.

## Template structure

The installed `style-sampling` guide identifies `collage-explainer` and its `american-policy` series. This is the layout described in that guide. These paths are **expected, absent from this directory and unverified**.

```text
templates/collage-explainer/
├── CHANNEL.md                Identity, titles, captions and rights
└── series/american-policy/
    ├── TEMPLATE.md           Topic fit, runtime and episode structure
    ├── REMIX.md              Episode workflow and checkpoints
    ├── voice.md              Narration and pacing
    ├── frame.md              Picture composition
    ├── editing.md            Cuts and graphic choices
    ├── footage.md            Asset selection and sourcing
    ├── sound.md              Music and effects
    └── kit/
        └── README.md         Starter project, tools and prerequisites
```

The guide describes a series about American policy and history. The Maine crossing gives this science story a U.S. setting. With template access, first check the topic against the series brief, then match each planned shot to the kit. The collage treatments below are original proposals.

## Scene plan

The cut follows a single pencil mark from a tide table to a paper Earth and back. The timings are estimates. [STORYBOARD.md](STORYBOARD.md) has the reading windows, sound cues and source key for each shot.

| Time    | Picture                                                                                                                                                                                                     | Draft narration or sound                                                                                          |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| 0–7 s   | **The vanishing walk** Hold the same view from Bar Harbor. A torn strip of blue covers the footprints on the gravel bar, leaving the trees on Bar Island in place.                                          | At low tide, you can walk to this island in Maine. Hours later, the path is underwater.                           |
| 7–10 s  | **How Tides Work** Lift the blue strip to reveal the title cut from a tide table. A pencil circles the afternoon low.                                                                                       | _A paper rip, then a pencil stroke._                                                                              |
| 10–18 s | **Two afternoons** Lay two dated forecast strips over the same map. Underline the afternoon lows in turn. Keep both dates visible.                                                                          | Tuesday’s afternoon low is at two fifty-four. Wednesday’s is at three forty-eight. Why the shift?                 |
| 18–26 s | **Three pulls** Match the pencil circle to a paper Earth. Pin the Moon on the right. At the near edge, center and far edge, point all three arrows toward the Moon, longest at the near edge.               | The Moon pulls on the whole Earth. It pulls hardest on the near side, least on the far side.                      |
| 26–34 s | **Why two sides?** Trace the center arrow onto each edge and subtract it. Only the differences point apart. Slip a blue oval around the globe, with the two high sides aligned with the Moon.               | The near side gets pulled ahead of Earth’s center. The far side lags behind. That difference stretches the ocean. |
| 34–42 s | **A coast turns** Turn a pin on the idealized globe past two highs and two lows. Cut to the Sun, Earth and Moon lined up, then move the Moon a quarter turn. Narrow the gap between the high and low marks. | As Earth turns, many coasts see two highs and two lows. The Sun’s gravity changes the tidal range.                |
| 42–50 s | **The moving target** Freeze the old Moon position in pencil. Advance the Moon along its orbit in the direction of Earth’s spin. The coast pin turns a little farther to line up again.                     | Meanwhile, the Moon moves. Our spot on Earth takes about fifty extra minutes to face the Moon again.              |
| 50–57 s | **Back to the bar** Match the arc of the orbit to the bay’s outline. Lay the forecast strips across the shoreline. Draw a bracket between the two afternoon lows and write the difference.                  | Coastlines and water depth shape local tides. Here, Wednesday’s afternoon low comes fifty-four minutes later.     |
| 57–60 s | **The path returns** Return to the opening crop. The water pulls back from the same footprints. Hold “Same path. Different tide.” over exposed gravel.                                                      | _One footstep, then surf alone._                                                                                  |

## Evidence

**The two lows.** At Bar Harbor on December 22 and 23, 2026, the predicted afternoon lows are 14:54 and 15:48 Eastern Standard Time. Their clock times differ by (15 × 60 + 48) − (14 × 60 + 54) = **54 minutes**. The interval between the lows is one day plus those 54 minutes. The average lunar day is about 24 hours 50 minutes. A particular harbor’s tides need not shift by exactly 50 minutes each day.

- **A** · [Maine Trail Finder, Acadia National Park — Bar Island](https://www.mainetrailfinder.com/trails/trail/acadia-national-park-bar-island) describes the gravel bar exposed around low tide. The example gives no safe crossing times.
- **B** · [NOAA station 8413320](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/8413320.json) identifies Bar Harbor. [NOAA’s two-day prediction query](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=HF_Tides_Plan&begin_date=20261222&end_date=20261223&datum=MLLW&station=8413320&time_zone=lst_ldt&units=english&interval=hilo&format=csv) supplies the eight rows in [bar-harbor.csv](bar-harbor.csv). H and L mark predicted highs and lows. Heights are in feet relative to mean lower low water. The film uses the local times only.
- **C** · [NASA, Tides](https://science.nasa.gov/moon/tides/) explains the difference in lunar gravity across Earth. The two-sided ocean is a simplified model with exaggerated heights. It cannot predict the instant of high water at a real port.
- **D** · [NOAA, Types and Causes of Tidal Cycles](https://oceanservice.noaa.gov/education/tutorial_tides/tides07_cycles.html) explains why some coasts have one daily high and others have two.
- **E** · [NOAA, Spring and Neap Tides](https://oceanservice.noaa.gov/facts/springtide.html) explains how the positions of the Sun and Moon affect the difference between high and low water.
- **F** · [NOAA, The Lunar Day](https://oceanservice.noaa.gov/education/tutorial_tides/tides05_lunarday.html) explains the extra rotation as the Moon moves in orbit.
- **G** · [NOAA, Other Effects on Tides](https://oceanservice.noaa.gov/education/tutorial_tides/tides08_othereffects.html) covers shoreline shape, bays and water depth.

## Files created

| File                             | Contents                                                                 |
| -------------------------------- | ------------------------------------------------------------------------ |
| [out.md](out.md)                 | This report, the expected template layout, the scene plan and references |
| [STORYBOARD.md](STORYBOARD.md)   | Editable outline with nine timed scenes and draft English narration      |
| [bar-harbor.csv](bar-harbor.csv) | Local copy of NOAA predictions for the two dates                         |
| [SPEC.md](SPEC.md)               | Proposed picture, sound and science checks                               |
| [STORYLINES.md](STORYLINES.md)   | The chosen approach and two alternate openings                           |
| [CLAUDE.md](CLAUDE.md)           | Scope, decisions and how to resume the project                           |
| [GAPS.md](GAPS.md)               | Access and topic-fit questions to resolve before production              |
| [LOG.md](LOG.md)                 | Work completed and where production stopped                              |

No footage, music, voice recording or rendered media was created or licensed. The source links document facts only.
