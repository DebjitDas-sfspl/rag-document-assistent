from sarvamai import SarvamAI, AsyncSarvamAI

from app.infrastructure.settings import settings


def get_sarvam_client() -> SarvamAI:

    return SarvamAI(
        api_subscription_key=settings.SARVAM_API_KEY
    )

def get_async_sarvam_client() -> AsyncSarvamAI:
    return AsyncSarvamAI(
        api_subscription_key=settings.SARVAM_API_KEY
    )