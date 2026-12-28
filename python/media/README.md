# Media

Work with video, images and recordings. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

## Images

| Source | Scenario | Launch command |
| --- | --- | --- |
| [image_generation](images/image_generation.py) | An agent that draws, whatever provider it converses with | `uv run --locked --extra openai python -m media.images.image_generation` |
| [image_generation_options](images/image_generation_options.py) | Typed image options and observable outcomes. mock by default, no key required | `uv run --locked --extra openai python -m media.images.image_generation_options` |

## Recording

| Source | Scenario | Launch command |
| --- | --- | --- |
| [pyav_video_recorder](recording/pyav_video_recorder.py) | PyAV video recorder: H.264 webcam capture to compressed MP4 | `uv run --locked --extra local-video --extra video python -m media.recording.pyav_video_recorder` |
| [room_media_recorder](recording/room_media_recorder.py) | Room-level media recording: mic + webcam → single MP4 | `uv run --locked --extra local-audio --extra local-video --extra video python -m media.recording.room_media_recorder` |
| [room_recording_on_demand](recording/room_recording_on_demand.py) | Record a room on demand, and write a trace no member receives | `uv run --locked python -m media.recording.room_recording_on_demand` |
| [webcam_recording](recording/webcam_recording.py) | Webcam recording: capture camera to MP4 file | `uv run --locked --extra local-video python -m media.recording.webcam_recording` |

## Video

| Source | Scenario | Launch command |
| --- | --- | --- |
| [avatar_call](video/avatar_call.py) | SIP video call with a mock, local MuseTalk or remote WebSocket avatar | `uv run --locked --extra sip --extra video --extra video-overlay --extra local-video --extra webrtc-aec --extra deepgram --extra elevenlabs --extra providers python -m media.video.avatar_call` |
| [face_touch_guard](video/face_touch_guard.py) | Face touch guard — alerts when you touch your face | `uv run --locked --extra local-video --extra mediapipe python -m media.video.face_touch_guard` |
| [video_live_subtitles](video/video_live_subtitles.py) | Live translated subtitles on webcam video | `uv run --locked --extra local-video --extra local-audio --extra deepgram --extra sherpa-onnx --extra providers python -m media.video.video_live_subtitles` |
| [webcam_assistant](video/webcam_assistant.py) | Webcam assistant — chat with Claude about what your camera sees | `uv run --locked --extra providers --extra local-video --extra openai python -m media.video.webcam_assistant` |
| [webcam_censor](video/webcam_censor.py) | Webcam censor with recording | `uv run --locked --extra local-video --extra video python -m media.video.webcam_censor` |
| [webcam_vision](video/webcam_vision.py) | Webcam vision: camera frames analyzed by AI | `uv run --locked --extra local-video python -m media.video.webcam_vision` |
| [webrtc_video](video/webrtc_video.py) | WebRTC audio+video with vision analysis | `uv run --locked --extra fastrtc --extra providers --extra deepgram --extra elevenlabs --extra openai uvicorn media.video.webrtc_video:app` |
| [websocket_video](video/websocket_video.py) | WebSocket video streaming from a browser | `uv run --locked --extra web --extra websocket-video --extra websocket uvicorn media.video.websocket_video:app` |
