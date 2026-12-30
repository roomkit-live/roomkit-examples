//! Say a phrase to open a GPT-Live call, heard by a recognizer whose license allows
//! commercial use (RFC §12.12).
//!
//! The call is the one of the `wake_word` example, with the same settings and the same
//! Spotify tools. Only the local recognizer differs: TinyASR replaces Kroko. Its code and
//! weights are under the Apache License 2.0. It uses almost no CPU in silence and more
//! during speech, and similar names wake it more often.
//!
//! ```sh
//! OPENAI_API_KEY=... cargo run --locked --release \
//!     --features webrtc-aec,tinyasr --example wake_word_tinyasr -- "salut marcel"
//! ```
//!
//! The first run downloads the French pack (34 MB). Add `--mock` to hear the replayed
//! audio from a local echo, without a key. `MAX_DISTANCE` is how far from the phrase
//! speech may sound: 0.125 by default. Lower it, to 0.0625 for example, if similar names
//! open a call.
#![expect(
    clippy::print_stdout,
    clippy::print_stderr,
    reason = "a command-line example says when to speak and what was heard"
)]
mod call;

use roomkit::ChannelError;
use roomkit_providers_tinyasr::{TinyAsrWakeWordConfig, TinyAsrWakeWordDetector};
use std::sync::Arc;

#[tokio::main]
async fn main() -> Result<(), ChannelError> {
    let arguments = call::arguments()?;
    let config = TinyAsrWakeWordConfig::default();
    let detector = TinyAsrWakeWordDetector::french(
        call::model_directory("tinyasr-fr-de").await?,
        &arguments.phrases,
        &TinyAsrWakeWordConfig {
            max_distance: call::max_distance(config.max_distance)?,
            ..config
        },
    )?;
    call::serve(arguments, Arc::new(detector)).await
}
