//! Deterministic clocks, recording transports and checks used by the examples.

#![expect(clippy::print_stdout, reason = "an example prints what it ran")]

mod checks;
mod clock;
mod observe;
mod print;
mod recording;
mod text;

pub use self::checks::Checks;
pub use self::clock::{Clock, kit, kit_with};
pub use self::observe::{Log, framework_events};
pub use self::print::{every_row, is_deleted, is_edited, print_timeline, timeline};
pub use self::recording::recording;
pub use self::text::text_of;
