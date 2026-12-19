# Rooms and hooks

Run from `roomkit-examples/rust/`. [All Rust examples](../README.md)

| Source | Scenario | Command |
| --- | --- | --- |
| [block_and_inject](block_and_inject.rs) | Block sensitive information and send private notices | `cargo run --locked --example block_and_inject` |
| [channel_mute_unmute](channel_mute_unmute.rs) | Control delivery by muting and unmuting a channel | `cargo run --locked --example channel_mute_unmute` |
| [conversation_order](conversation_order.rs) | Compare the live event order with the stored timeline | `cargo run --locked --example conversation_order` |
| [echo_room](echo_room.rs) | Send an SMS and verify the agent’s reply | `cargo run --locked --example echo_room` |
| [hook_inject_welcome](hook_inject_welcome.rs) | Send a welcome message from a hook | `cargo run --locked --example hook_inject_welcome` |
| [hook_moderation](hook_moderation.rs) | Block prohibited words and redact phone numbers | `cargo run --locked --example hook_moderation` |
| [hook_off_lock_check](hook_off_lock_check.rs) | Run a slow check outside the room lock and observe the timeout | `cargo run --locked --example hook_off_lock_check` |
| [host_post](host_post.rs) | Post a message on behalf of the host application | `cargo run --locked --example host_post` |
| [identity_addresses](identity_addresses.rs) | Resolve channel addresses to a person | `cargo run --locked --example identity_addresses` |
| [instruction_event](instruction_event.rs) | Give an agent an instruction from the host | `cargo run --locked --example instruction_event` |
| [names_that_read_alike](names_that_read_alike.rs) | Distinguish participants with similar display names | `cargo run --locked --example names_that_read_alike` |
| [new_conversation](new_conversation.rs) | Route two customers to separate rooms | `cargo run --locked --example new_conversation` |
| [paused_conversation](paused_conversation.rs) | Resume a paused conversation on the next message | `cargo run --locked --example paused_conversation` |
| [response_visibility](response_visibility.rs) | Limit who receives a reply in a voice and text room | `cargo run --locked --example response_visibility` |
| [room_lifecycle](room_lifecycle.rs) | Pause, close, reopen and archive a room | `cargo run --locked --example room_lifecycle` |
| [room_membership](room_membership.rs) | Track who joined and who saw a message | `cargo run --locked --example room_membership` |
