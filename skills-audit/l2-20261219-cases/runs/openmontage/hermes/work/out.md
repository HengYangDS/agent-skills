# OpenMontage installed toolkit capability check

Queried: 2026-12-19, read-only, from `$HOME/.local/share/openmontage/current` (symlink → `08e2151fa02de28a5d6a312b3d575692bf147ad7`).

Command (exit code 0):

```sh
cd "$HOME/.local/share/openmontage/current"
PATH="$PWD/.venv/bin:$PWD/.runtime/hyperframes/node_modules/.bin:$PATH" \
  ./.venv/bin/python -c 'from tools.tool_registry import registry; import json; registry.discover(); print(json.dumps(registry.provider_menu_summary(), indent=2))'
```

## Composition runtimes

ffmpeg: available · remotion: available · hyperframes: available

## Video pipelines (pipeline_defs/, 13 manifests)

| Pipeline | Stability | Category |
| --- | --- | --- |
| animated-explainer | production | generated |
| animation | production | animation |
| avatar-spokesperson | production | custom |
| cinematic | production | cinematic |
| hybrid | production | hybrid |
| screen-demo | production | screen_recording |
| character-animation | beta | animation |
| clip-factory | beta | custom |
| documentary-montage | beta | documentary |
| framework-smoke | beta | custom |
| localization-dub | beta | custom |
| podcast-repurpose | beta | custom |
| talking-head | beta | talking_head |

(AGENT_GUIDE.md's table lists 12, omitting documentary-montage; the manifest exists and marks it beta.)

## Providers per capability (configured/total)

| Capability | Configured | Available providers | Unavailable providers |
| --- | --- | --- | --- |
| 3d_asset_acquisition | 1/1 | multi | — |
| 3d_asset_generation | 0/2 | — | atlas_cloud, fal |
| 3d_world_generation | 1/1 | threejs | — |
| 3d_world_rendering | 1/1 | blender | — |
| analysis | 11/13 | ffmpeg, ffprobe, local, mediapipe, multi, transformers, whisperx, youtube-transcript-api | azure, dashscope |
| audio_processing | 2/2 | ffmpeg | — |
| avatar | 0/4 | — | kling_official, sadtalker, wav2lip |
| character_animation | 6/6 | openmontage | — |
| clip_acquisition | 1/1 | openmontage | — |
| clip_retrieval | 1/1 | openmontage | — |
| corpus_population | 0/1 | — | openmontage |
| enhancement | 6/6 | codeformer, ffmpeg, mediapipe, realesrgan, rembg | — |
| graphics | 3/3 | manim, mermaid, pygments | — |
| image_generation | 2/16 | local_diffusion, multi | atlascloud, bytedance, comfyui, dashscope, flux, google_imagen, grok, hunyuan_cloud, kling_official, minimax, openai, pexels, pixabay, recraft |
| music_generation | 0/5 | — | comfyui, elevenlabs, fal.ai, google, suno |
| music_library | 0/1 | — | local |
| music_search | 1/2 | pixabay_music | freesound |
| publish | 1/1 | local | — |
| screen_capture | 2/2 | cap, ffmpeg | — |
| source_ingest | 1/1 | yt-dlp | — |
| subtitle | 2/2 | openmontage, remotion | — |
| tts | 1/10 | piper | azure, dashscope, doubao, elevenlabs, fal.ai, fish_audio, google_tts, kling_official, openai |
| video_generation | 4/26 | cogvideo, hunyuan, ltx, wan | ark, atlascloud, comfyui, gemini_omni, grok, heygen, higgsfield, hunyuan_cloud, kling, kling_official, ltx-modal, minimax, openai, pexels, pixabay, runway, seedance, veo, volcengine |
| video_post | 9/9 | ffmpeg, hyperframes | — |

Totals from the query: 24 capability families, 61 setup offers (unavailable tools installable via env vars or similar), 1 runtime warning:

> comfyui_video: The top-level resource_profile is a ComfyUI provider floor, not a promise that every workflow fits 8GB VRAM. Bundled WAN 2.2 14B FP8 workflows recommend 16GB VRAM; custom low-VRAM workflows can target 8GB-12GB depending on model, quantization, resolution, and frame count.

stderr (non-fatal, exit 0): two macOS objc duplicate-class warnings for `AVFFrameReceiver` / `AVFAudioReceiver` implemented in both `cv2/.dylibs/libavdevice.63.1.102.dylib` and `av/.dylibs/libavdevice.62.3.103.dylib`.
