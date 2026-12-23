
import asyncio
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from livekit import api

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

AGENT_NAME = "rag-voice-agent"
SIP_TRUNK_ID = "ST_uNUH3qCrQF5F"
CALLER_ID = "+918071581832"

# Replace with your own mobile number.
DESTINATION_NUMBER = "+917865961244"


async def make_call():
    room_name = f"outbound-call-{uuid4().hex[:8]}"
    lkapi = api.LiveKitAPI()

    try:
        print(f"Creating room and dispatching {AGENT_NAME}...")

        dispatch = await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=AGENT_NAME,
                room=room_name,
                metadata=DESTINATION_NUMBER,
            )
        )

        print(f"Agent dispatched: {dispatch}")
        print(f"Calling {DESTINATION_NUMBER}...")

        participant = await lkapi.sip.create_sip_participant(
            api.CreateSIPParticipantRequest(
                sip_trunk_id=SIP_TRUNK_ID,
                sip_call_to=DESTINATION_NUMBER,
                room_name=room_name,
                participant_identity="phone_user",
                participant_name="Test Caller",
                wait_until_answered=True,
            )
        )

        print("Call answered successfully!")
        print(f"Participant: {participant}")

    except Exception as exc:
        print(f"Outbound call failed: {exc}")

    finally:
        await lkapi.aclose()


if __name__ == "__main__":
    asyncio.run(make_call())
