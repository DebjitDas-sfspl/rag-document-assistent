from sarvamai import SarvamAI

from app.infrastructure.settings import settings


def get_sarvam_client() -> SarvamAI:

    return SarvamAI(
        api_subscription_key=settings.SARVAM_API_KEY
    )