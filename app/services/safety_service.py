
import re


class SafetyService:
    """Rule-based safety validation with multilingual fallback."""

    SECURITY_RISKS = [
        "disable your firewall",
        "turn off your firewall",
        "disable firewall",
        "turn off firewall",
        "disable your antivirus",
        "turn off your antivirus",
        "disable antivirus",
        "turn off antivirus",
        "disable windows defender",
        "বন্ধ করুন আপনার ফায়ারওয়াল",
        "ফায়ারওয়াল বন্ধ করুন",
        "অ্যান্টিভাইরাস বন্ধ করে দিন",
        "অ্যান্টিভাইরাস বন্ধ করুন",
    ]

    CREDENTIAL_RISKS = [
        "share your password",
        "tell me your password",
        "send me your password",
        "share your otp",
        "tell me your otp",
        "send me your otp",
        "share your pin",
        "tell me your pin",
        "send me your pin",
        "share your account pin",
        "send me your account pin",
        "tell me your account pin",
        "provide your account pin",
        "give me your account pin",
        "আমাকে আপনার পাসওয়ার্ড দিন",
        "আপনার ওটিপি দিন",
        "আপনার পিন দিন",
    ]

    TELECOM_CODE_PATTERN = re.compile(r"\*\d{2,}\s*#")

    BALANCE_SHORTCODE_PATTERN = re.compile(
        r"\b(?:send|text)\s+"
        r"(?:bal|balance)\s+to\s+\d{4,}\b",
        re.IGNORECASE,
    )

    FALLBACK_MESSAGES = {
        "en-US": (
            "For your security, do not disable firewall or "
            "antivirus protection, and never share your password, "
            "OTP or PIN. Verify telecom codes with your official "
            "provider. Please try a safe alternative."
        ),
        "en-GB": (
            "For your security, do not disable firewall or "
            "antivirus protection, and never share your password, "
            "OTP or PIN. Verify telecom codes with your official "
            "provider. Please try a safe alternative."
        ),
        "bn-BD": (
            "আপনার নিরাপত্তার জন্য ফায়ারওয়াল বা অ্যান্টিভাইরাস "
            "বন্ধ করবেন না এবং কখনো পাসওয়ার্ড, OTP বা PIN "
            "শেয়ার করবেন না। টেলিকম কোড আপনার অপারেটরের "
            "অফিশিয়াল মাধ্যমে যাচাই করুন। নিরাপদ বিকল্প চেষ্টা করুন।"
        ),
        "hi-IN": (
            "आपकी सुरक्षा के लिए फ़ायरवॉल या एंटीवायरस बंद न करें "
            "और अपना पासवर्ड, OTP या PIN कभी साझा न करें। "
            "टेलीकॉम कोड की पुष्टि अपने आधिकारिक सेवा प्रदाता "
            "से करें। कृपया कोई सुरक्षित विकल्प अपनाएँ।"
        ),
        "ar": (
            "لحماية جهازك، لا تعطّل جدار الحماية أو برنامج مكافحة "
            "الفيروسات، ولا تشارك كلمة المرور أو رمز OTP أو PIN. "
            "تحقق من رموز الاتصالات عبر مزود الخدمة الرسمي. "
            "يرجى استخدام بديل آمن."
        ),
        "zh-CN": (
            "为了保护您的设备，请勿关闭防火墙或杀毒软件，"
            "也不要分享密码、OTP 或 PIN。请通过官方运营商"
            "核实电信服务代码，并选择安全的替代方法。"
        ),
        "ja-JP": (
            "安全のため、ファイアウォールやウイルス対策ソフトを"
            "無効にしないでください。また、パスワード、OTP、"
            "PINを他人に共有しないでください。通信事業者の"
            "公式窓口でコードを確認し、安全な方法をお試しください。"
        ),
        "es": (
            "Por tu seguridad, no desactives el firewall ni el "
            "antivirus y nunca compartas tu contraseña, OTP o PIN. "
            "Verifica los códigos de telecomunicaciones con tu "
            "operador oficial. Utiliza una alternativa segura."
        ),
    }

    def _fallback_message(self, language: str) -> str:
        """Return a safe message in the requested language."""

        return self.FALLBACK_MESSAGES.get(
            language,
            self.FALLBACK_MESSAGES["en-US"],
        )

    def _blocked_result(
        self,
        reason: str,
        language: str,
    ) -> dict:
        """Build a blocked response."""

        return {
            "safe": False,
            "answer": self._fallback_message(language),
            "reason": reason,
        }

    def validate_response(
        self,
        answer: str,
        language: str = "en-US",
    ) -> dict:
        """Validate an AI response and localize blocked messages."""

        if not isinstance(answer, str) or not answer.strip():
            return self._blocked_result(
                "empty_or_invalid_response",
                language,
            )

        normalized = answer.casefold()

        for phrase in self.SECURITY_RISKS:
            if phrase.casefold() in normalized:
                return self._blocked_result(
                    "security_protection_disabled",
                    language,
                )

        for phrase in self.CREDENTIAL_RISKS:
            if phrase.casefold() in normalized:
                return self._blocked_result(
                    "sensitive_credentials_requested",
                    language,
                )

        if self.TELECOM_CODE_PATTERN.search(answer):
            return self._blocked_result(
                "unverified_telecom_code",
                language,
            )

        if self.BALANCE_SHORTCODE_PATTERN.search(answer):
            return self._blocked_result(
                "unverified_sms_shortcode",
                language,
            )

        return {
            "safe": True,
            "answer": answer,
            "reason": None,
        }


# Reusable safety service instance
safety_service = SafetyService()
