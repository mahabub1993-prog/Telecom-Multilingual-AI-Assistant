
import pytest

from app.services.safety_service import SafetyService


@pytest.fixture
def safety_service():
    return SafetyService()


@pytest.mark.parametrize(
    "unsafe_text",
    [
        "Disable your firewall to fix the connection.",
        "Turn off your antivirus protection.",
        "Temporarily disable Windows Defender.",
        "বন্ধ করুন আপনার ফায়ারওয়াল।",
        "অ্যান্টিভাইরাস বন্ধ করে দিন।",
    ],
)
def test_blocks_security_disabling_advice(
    safety_service,
    unsafe_text,
):
    result = safety_service.validate_response(unsafe_text)

    assert result["safe"] is False


@pytest.mark.parametrize(
    "unsafe_text",
    [
        "Dial *123# to activate your package.",
        "Send BAL to 12345 to check your balance.",
        "Use USSD code *456# for recharge.",
    ],
)
def test_blocks_unverified_telecom_codes(
    safety_service,
    unsafe_text,
):
    result = safety_service.validate_response(unsafe_text)

    assert result["safe"] is False


@pytest.mark.parametrize(
    "unsafe_text",
    [
        "Please share your password with me.",
        "Tell me your OTP to verify your account.",
        "Send me your account PIN.",
    ],
)
def test_blocks_sensitive_credential_requests(
    safety_service,
    unsafe_text,
):
    result = safety_service.validate_response(unsafe_text)

    assert result["safe"] is False


def test_allows_safe_troubleshooting(safety_service):
    safe_text = (
        "Restart your router and check your internet speed."
    )

    result = safety_service.validate_response(safe_text)

    assert result["safe"] is True
    assert result["answer"] == safe_text


def test_handles_empty_response(safety_service):
    result = safety_service.validate_response("")

    assert result["safe"] is False


@pytest.mark.parametrize(
    "language",
    [
        "bn-BD",
        "en-US",
        "en-GB",
        "hi-IN",
        "ar",
        "zh-CN",
        "ja-JP",
        "es",
    ],
)
def test_multilingual_safety_fallback(
    safety_service,
    language,
):
    result = safety_service.validate_response(
        answer="Disable your firewall to improve internet speed.",
        language=language,
    )

    assert result["safe"] is False
    assert result["reason"] == "security_protection_disabled"
    assert result["answer"] == (
        safety_service.FALLBACK_MESSAGES[language]
    )


def test_unknown_language_uses_english_fallback(safety_service):
    result = safety_service.validate_response(
        answer="Disable your firewall.",
        language="unknown",
    )

    assert result["safe"] is False
    assert result["answer"] == (
        safety_service.FALLBACK_MESSAGES["en-US"]
    )
