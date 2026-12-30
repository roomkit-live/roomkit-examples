//! Say a phrase to open a GPT-Live call, with no model listening in the cloud
//! before it (RFC §12.12).
//!
//! The microphone belongs to a capture source. Between calls, RoomKit's
//! `WakeWordListener` runs the local Kroko recognizer on it and nothing leaves
//! the machine. Once the phrase is heard, the recognizer is detached and the
//! session replays the microphone from just before the phrase: a request said
//! in the same breath reaches GPT-Live whole. The call stays open for what follows.
//! It ends when the caller says goodbye or has not spoken for `QUIET_SECONDS` (30 by
//! default), and the recognizer listens again.
//!
//! ```sh
//! OPENAI_API_KEY=... cargo run --locked --release \
//!     --features webrtc-aec,sherpa-onnx --example wake_word -- "salut marcel"
//! ```
//!
//! The first run downloads the recognizer (57 MB, for noncommercial use). For weights that
//! allow commercial use, run the `wake_word_tinyasr` example. Add `--mock` to hear the
//! replayed audio from a local echo, without a key. `MAX_DISTANCE` is how far from the
//! phrase speech may sound: 0.125 by default, more if the phrase is missed.
//!
//! `OPENAI_LIVE_VOICE` selects the voice: `sillage` and `brise` are French.
//! `VOICE_STYLE` describes how it should sound, in your own words.
//! `OPENAI_REASONING_MODEL` selects the backend, the model that uses the tools:
//! `gpt-6-luna` by default.
//!
//! # Music
//!
//! Set `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` as well and say "salut marcel,
//! je veux écouter Nirvana". The assistant then has tools of a Spotify MCP server
//! (RFC §21.2).
//!
//! Create the application at <https://developer.spotify.com/dashboard> with the Web
//! API and the redirect URI `http://127.0.0.1:8888/callback`, or set
//! `SPOTIFY_REDIRECT_URI` to the one you registered. Its owner needs Spotify Premium.
//! The server runs with `uvx` (<https://docs.astral.sh/uv>), opens a browser to sign in
//! the first time, and keeps its tokens in `~/.spotify-mcp`. Open Spotify on the device
//! that should play.
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "a command-line example says when to speak and what was heard"
)]
mod call;

use roomkit::ChannelError;
use roomkit_providers_sherpa_onnx::{SherpaOnnxWakeWordConfig, SherpaOnnxWakeWordDetector};
use std::{env, path::PathBuf, sync::Arc};

#[tokio::main]
async fn main() -> Result<(), ChannelError> {
    let arguments = call::arguments()?;
    let config = SherpaOnnxWakeWordConfig::default();
    let detector = SherpaOnnxWakeWordDetector::kroko_fr(
        kroko_directory().await?,
        &arguments.phrases,
        &SherpaOnnxWakeWordConfig {
            max_distance: call::max_distance(config.max_distance)?,
            ..config
        },
    )?;
    call::serve(arguments, Arc::new(detector)).await
}

async fn kroko_directory() -> Result<PathBuf, ChannelError> {
    match env::var_os("SHERPA_STT_MODEL_DIR") {
        Some(directory) => Ok(directory.into()),
        None => call::model_directory("zipformer-fr-kroko-2025-08-06").await,
    }
}
