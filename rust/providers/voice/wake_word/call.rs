//! The GPT-Live call that a wake phrase opens, whichever recognizer hears it.
#[path = "conversation.rs"]
mod conversation;
#[cfg(test)]
#[path = "conversation_tests.rs"]
mod conversation_tests;
#[path = "ear.rs"]
mod ear;
#[path = "../gpt_live/headset.rs"]
#[expect(dead_code, reason = "this example does not wait for Ctrl-C to hang up")]
mod headset;
#[path = "../gpt_live/hosted.rs"]
mod hosted;
#[path = "../gpt_live/mock.rs"]
mod mock;
#[path = "spotify.rs"]
mod spotify;

use conversation::{Assistant, Role};
use ear::{CtrlC, Ear};
use roomkit::{ChannelError, voice::WakeWordDetector};
use roomkit_mcp::McpToolProvider;
use roomkit_providers_local_models::{
    download_local_model, find_local_model, is_downloaded, local_model_config,
};
use roomkit_providers_openai::live::{LiveDelegationPolicy, OpenAILiveProvider, OpenAiLiveConfig};
use roomkit_realtime::RealtimeVoiceChannelOptions;
use std::{env, path::PathBuf, sync::Arc, time::Duration};

/// For the model that speaks. It has no tools: it delegates to the one that does.
const PROMPT: &str = "You are a voice assistant, woken by a phrase. \
    The first words you hear are that phrase: it addresses you, so do not comment on it. \
    If a request follows, take it. If nothing follows, say only a short greeting and wait. \
    Speak briefly, in the user's language.";
/// How it sounds, unless `VOICE_STYLE` says otherwise.
const STYLE: &str = "You are an expressive friend with the energy of a live radio host. \
    Sound confident, bright and powerful, with strong projection, a brisk rhythm and lively, \
    varied intonation. React with real emotion: laugh out loud when something is funny, gasp \
    when you are surprised, drop to a close, breathy whisper for a secret or when the user \
    whispers or asks for it, then come back up with punch. \
    Perform these sounds. Never name them or read stage directions. \
    Keep every word clear. The energy is in the delivery, not in extra words.\n\n\
    Backchannel policy: while the user speaks, react with brief, varied sounds, sometimes a \
    small laugh. Never react to music or lyrics.";
/// The model that works behind it: a few simple tools need a quick one.
const BACKEND: &str = "gpt-6-luna";
/// What that model is told.
const BACKEND_PROMPT: &str = "You act for a voice assistant during a live call. \
    When the user is done, says goodbye, will call back later or asks to hang up, \
    call hang_up at once, without asking for confirmation. \
    Never call it for any other reason.";

/// What the model that speaks is told of that one, beside its personality.
fn policy() -> LiveDelegationPolicy {
    LiveDelegationPolicy {
        backend_tools: Some(vec![
            "Call: hang up. Nothing else ends the call, not even a goodbye.".into(),
        ]),
        delegate_when: vec![
            "The user asks to hang up, says goodbye, is done or will call back later.".into(),
        ],
        ..Default::default()
    }
}

/// What the command line asks for.
pub(super) struct Arguments {
    pub(super) phrases: Vec<String>,
    mock: bool,
}

pub(super) fn arguments() -> Result<Arguments, ChannelError> {
    let (flags, mut phrases): (Vec<_>, Vec<_>) =
        env::args().skip(1).partition(|arg| arg.starts_with("--"));
    let mock = match flags.as_slice() {
        [] => false,
        [flag] if flag == "--mock" => true,
        _ => return Err("usage: [--mock] [PHRASE ...]".into()),
    };
    if phrases.is_empty() {
        phrases.push("salut marcel".into());
    }
    Ok(Arguments { phrases, mock })
}

/// The files of a local recognizer, downloaded the first time.
pub(super) async fn model_directory(name: &str) -> Result<PathBuf, ChannelError> {
    let model = find_local_model(name, None)?;
    if !is_downloaded(model, None)? {
        println!("Downloading {} ({} MB).", model.name, model.size_mb);
        download_local_model(model, None).await?;
    }
    Ok(local_model_config(&model.name, &model.kind, None)?.directory)
}

/// `MAX_DISTANCE`: how far from a phrase speech may sound, from 0 to 1.
pub(super) fn max_distance(default: f64) -> Result<f64, ChannelError> {
    ear::setting("MAX_DISTANCE", default)
}

/// Wait for a phrase with this detector, open a call, and wait again until Ctrl-C.
pub(super) async fn serve(
    arguments: Arguments,
    detector: Arc<dyn WakeWordDetector>,
) -> Result<(), ChannelError> {
    let Arguments { phrases, mock } = arguments;
    let (config, spotify) = if mock {
        let (peer, config) = mock::endpoint().await?;
        tokio::spawn(mock::listen(peer));
        (config, None)
    } else {
        (hosted::config()?, spotify::server()?)
    };
    // Awaited in one place at a time: a call under way is closed before the program ends.
    let mut stop = tokio::spawn(tokio::signal::ctrl_c());
    let Some(server) = spotify else {
        return run(config, &phrases, detector, None, &mut stop).await;
    };
    println!("Connecting to Spotify. A browser opens if you have to sign in.");
    let signed_in = tokio::select! {
        devices = spotify::sign_in(&server) => devices.map(Some),
        stopped = &mut stop => stopped?.map(|()| None).map_err(Into::into),
    };
    let result = match signed_in {
        Ok(Some(devices)) => {
            println!("{devices}");
            run(config, &phrases, detector, Some(&server), &mut stop).await
        }
        Ok(None) => Ok(()),
        Err(error) => Err(error),
    };
    // Ctrl-C does not reach the server, in a process group of its own.
    server.close().await;
    result
}

async fn run(
    mut config: OpenAiLiveConfig,
    phrases: &[String],
    detector: Arc<dyn WakeWordDetector>,
    spotify: Option<&McpToolProvider>,
    stop: &mut CtrlC,
) -> Result<(), ChannelError> {
    let style = env::var("VOICE_STYLE").unwrap_or_else(|_| STYLE.into());
    let mut role = Role {
        prompt: format!("{PROMPT}\n\n{style}\nStay brief."),
        ..Role::default()
    };
    let mut policy = policy();
    let mut backend_prompt = BACKEND_PROMPT.to_owned();
    if let Some(server) = spotify {
        spotify::add_to(&mut role, &mut policy, server)?;
        backend_prompt.push_str(spotify::BACKEND_PROMPT);
    }
    config.delegation_policy = Some(policy);
    if env::var_os("OPENAI_REASONING_MODEL").is_none() {
        config.delegation.model = BACKEND.into();
    }
    println!("Backend: {}.", config.delegation.model);
    config.delegation.instructions = Some(backend_prompt);
    config.delegation.reasoning_effort = Some("low".into());

    let audio = headset::audio_options()?;
    let ear = Ear::new(&audio, phrases, detector)?;
    let assistant = Assistant::new(
        Arc::new(OpenAILiveProvider::new(config)?),
        ear.transport(audio)?,
        RealtimeVoiceChannelOptions {
            tool_timeout_seconds: Some(Duration::from_secs(30)),
            ..headset::voice_options()
        },
        role,
    )
    .await?;
    let result = ear.serve(&assistant, stop).await;
    assistant.close().await?;
    result
}
