//! Record a finite local take through the real model without opening any devices.
use roomkit::{
    AttachChannelOptions, ChannelError, CreateRoomOptions, RoomKit, RoomKitOptions, VoiceChannel,
    VoiceChannelOptions, framework_aware,
    model::{ChannelId, ParticipantId},
    voice::{
        AudioChunk, AudioFrame, VoiceChannelSession, VoiceSession, VoiceSessionOptions,
        pipeline::{AudioPipelineConfig, DenoiserProvider},
    },
};
use std::{
    env, fs,
    path::PathBuf,
    sync::{Arc, Mutex},
};

async fn microphone(
    pipeline: AudioPipelineConfig,
) -> Result<(RoomKit, VoiceChannelSession), ChannelError> {
    let kit = RoomKit::new(RoomKitOptions::default());
    let id = ChannelId::new("mic")?;
    let room = kit.create_room(CreateRoomOptions::default()).await?.id;
    let voice = VoiceChannel::new(
        id.clone(),
        VoiceChannelOptions {
            pipeline: Some(pipeline),
            ..Default::default()
        },
    )?;
    kit.register_channel(framework_aware(voice.clone()))?;
    let binding = kit
        .attach_channel(&room, &id, AttachChannelOptions::default())
        .await?;
    let session = Arc::new(VoiceSession::new(
        "headset".into(),
        room.clone(),
        ParticipantId::new("caller")?,
        id,
        VoiceSessionOptions::default(),
    ));
    let input = voice.bind_session(session, &room, binding)?;
    Ok((kit, input))
}

/// Records the format the local models receive.
#[derive(Debug, Default)]
struct Formats(Mutex<Vec<(u32, u16, usize)>>);

impl DenoiserProvider for Formats {
    fn name(&self) -> &'static str {
        "formats"
    }
    fn process(&self, frame: &AudioFrame, _: &str) -> Result<AudioFrame, ChannelError> {
        self.0.lock().map_err(|e| e.to_string())?.push((
            frame.sample_rate,
            frame.channels,
            frame.data.len(),
        ));
        Ok(frame.clone())
    }
}

#[tokio::test]
async fn a_96_khz_microphone_reaches_the_local_models_at_16_khz() -> Result<(), ChannelError> {
    let formats = Arc::new(Formats::default());
    let mut pipeline = AudioPipelineConfig {
        denoiser: Some(Arc::<Formats>::clone(&formats)),
        ..Default::default()
    };
    super::convert_for_local_models(&mut pipeline);
    let (kit, input) = microphone(pipeline).await?;
    for _ in 0..50 {
        let mut chunk = AudioChunk::new(vec![0; 3840].into());
        chunk.sample_rate = 96_000;
        input.feed_audio(chunk).await?;
    }
    input.finish_input();
    input.wait().await?;
    kit.close().await?;
    let seen = formats.0.lock().map_err(|e| e.to_string())?;
    assert!(
        seen.iter()
            .all(|&(rate, channels, _)| (rate, channels) == (16_000, 1))
    );
    // One second of PCM16, minus what the converter still holds.
    let bytes: usize = seen.iter().map(|&(.., bytes)| bytes).sum();
    assert!((31_000..=32_000).contains(&bytes), "{bytes} bytes");
    Ok(())
}

#[tokio::test]
#[ignore = "requires DEBUG_TAPS_DIR, a local DENOISE model, and DENOISE_TEST_PCM (16 kHz mono speech)"]
async fn compare_a_recorded_take_through_the_real_pipeline() -> Result<(), ChannelError> {
    let mut pipeline = AudioPipelineConfig::default();
    super::configure(&mut pipeline, false, false)?;
    let with_gain = pipeline.agc.is_some() || pipeline.agc_config.is_some();
    let taps = pipeline.debug_taps.as_ref().ok_or("set DEBUG_TAPS_DIR")?;
    let dir = PathBuf::from(&taps.output_dir);
    assert!(pipeline.denoiser.is_some(), "select a local denoiser");
    let (kit, input) = microphone(pipeline).await?;
    let source = fs::read(env::var("DENOISE_TEST_PCM")?)?;
    for chunk in source.chunks(640) {
        input
            .feed_audio(AudioChunk::new(chunk.to_vec().into()))
            .await?;
    }
    input.finish_input();
    input.wait().await?;
    kit.close().await?;
    let before = fs::read(dir.join("headset_01_raw.wav"))?;
    let after = fs::read(dir.join("headset_04_post_denoiser.wav"))?;
    assert_eq!(before.get(44..), Some(source.as_slice()));
    assert_eq!(before.get(..44), after.get(..44));
    assert_eq!(before.len(), after.len());
    let denoiser_input = if with_gain {
        let gained = fs::read(dir.join("headset_03_post_agc.wav"))?;
        assert_ne!(before, gained);
        gained
    } else {
        before
    };
    assert_ne!(denoiser_input, after);
    Ok(())
}
