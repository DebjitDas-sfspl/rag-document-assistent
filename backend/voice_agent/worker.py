
import asyncio
import logging
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import (
    AgentSession,
    JobContext,
    UserStateChangedEvent,
    WorkerOptions,
    cli,
)

from voice_agent.config.agent_factory import create_voice_agent


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("voice-agent")

FIRST_SILENCE_TIMEOUT = 30
SECOND_SILENCE_TIMEOUT = 30


async def entrypoint(ctx: JobContext):
    logger.info("Connecting to LiveKit room...")

    await ctx.connect()

    logger.info("Connected to room: %s", ctx.room.name)

    agent = create_voice_agent()

    session = AgentSession(
        user_away_timeout=FIRST_SILENCE_TIMEOUT
    )

    idle_task: asyncio.Task | None = None

    async def handle_idle_caller():
        """Remind the caller, then disconnect if still inactive."""

        try:
            logger.info("Caller inactive. Sending first reminder.")

            await session.say(
                "Are you still there? "
                "I'm here if you need any help.",
                allow_interruptions=True,
            )

            await asyncio.sleep(SECOND_SILENCE_TIMEOUT)

            # Caller may have returned during the reminder.
            if session.user_state != "away":
                logger.info("Caller is active again.")
                return

            logger.info(
                "Caller remained inactive. Ending the call."
            )

            await session.say(
                "I haven't heard a response. "
                "I'll end this call now. "
                "Thank you for calling. Goodbye!",
                allow_interruptions=False,
            )

            await ctx.delete_room()

            logger.info("Inactive caller disconnected.")

        except asyncio.CancelledError:
            logger.info("Inactivity timer cancelled.")
            raise

        except Exception:
            logger.exception("Error during inactivity handling.")

    @session.on("user_state_changed")
    def on_user_state_changed(ev: UserStateChangedEvent):
        nonlocal idle_task

        logger.info(
            "User state changed: %s -> %s",
            ev.old_state,
            ev.new_state,
        )

        if ev.new_state == "away":
            if idle_task is None or idle_task.done():
                idle_task = asyncio.create_task(
                    handle_idle_caller()
                )

        elif ev.new_state in ("speaking", "listening"):
            if idle_task is not None and not idle_task.done():
                idle_task.cancel()
                idle_task = None

    await session.start(
        agent=agent,
        room=ctx.room,
    )

    logger.info("Voice agent session started.")


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            agent_name="rag-voice-agent",
        )
    )
