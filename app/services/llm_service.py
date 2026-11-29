
import json
from typing import Any

from groq import Groq

from app.core.config import settings
from app.tools import execute_tool


class LLMService:
    """Multilingual telecom AI service with safe local function calling."""

    SUPPORTED_LANGUAGES = {
        "auto", "bn-BD", "en-US", "en-GB",
        "hi-IN", "ar", "zh-CN", "ja-JP", "es",
    }

    DETECTED_LANGUAGES = {
        "bn-BD", "en-US", "en-GB", "hi-IN",
        "ar", "zh-CN", "ja-JP", "es", "unknown",
    }

    LANGUAGE_INSTRUCTIONS = {
        "bn-BD": "Respond in natural, clear Bangla used in Bangladesh.",
        "en-US": "Use American English spelling and expressions.",
        "en-GB": "Use British English spelling and expressions.",
        "hi-IN": "Respond in natural Hindi.",
        "ar": "Respond in clear, natural Arabic.",
        "zh-CN": "Respond in Simplified Chinese.",
        "ja-JP": "Respond in natural Japanese.",
        "es": "Respond in natural Spanish.",
    }

    MAX_TOOL_ROUNDS = 3
    MAX_TOOL_CALLS = 5

    # Only read-only customer support tools are available to the AI.
    TOOL_DEFINITIONS = [
        {
            "type": "function",
            "function": {
                "name": "check_data_balance",
                "description": (
                    "Check a customer's remaining mobile internet data, "
                    "total data, used data and usage percentage."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "phone_number": {
                            "type": "string",
                            "description": "Customer phone number.",
                        }
                    },
                    "required": ["phone_number"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "check_account_balance",
                "description": (
                    "Check a customer's prepaid account or monetary balance."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "phone_number": {
                            "type": "string",
                            "description": "Customer phone number.",
                        }
                    },
                    "required": ["phone_number"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_available_packages",
                "description": (
                    "Find available mobile data packages, plans and prices."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "enum": ["all", "daily", "weekly", "monthly"],
                            "description": "Package duration category.",
                        },
                        "max_price": {
                            "type": "number",
                            "description": "Optional maximum package price.",
                        },
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "check_network_status",
                "description": (
                    "Check a customer's mobile network status, "
                    "network technology and signal strength."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "phone_number": {
                            "type": "string",
                            "description": "Customer phone number.",
                        }
                    },
                    "required": ["phone_number"],
                },
            },
        },
    ]

    def __init__(self):
        self.client = Groq(
            api_key=settings.groq_api_key.get_secret_value()
        )
        self.model = settings.groq_model

        self.system_prompt = """
You are a professional Multilingual Telecom Customer Support AI Assistant.

YOUR ROLE:
Help customers with internet services, mobile network problems,
data packages, billing, payments, technical troubleshooting
and general telecom support.

SUPPORTED LANGUAGES:
Bangla (bn-BD), US English (en-US), UK English (en-GB),
Hindi (hi-IN), Arabic (ar), Simplified Chinese (zh-CN),
Japanese (ja-JP), Spanish (es).

LANGUAGE RULES:
- Automatically identify the customer's language.
- Understand Banglish and identify it as bn-BD.
- Reply to Banglish in Bangla script.
- For mixed-language messages, use the dominant language.
- Follow explicitly selected language preferences.
- Use natural grammar and spelling.

CUSTOMER DATA PROTECTION:
- Never invent customer names, phone numbers, account details,
  balances, data usage, packages, bills or payment status.
- Never claim account access without an authorized tool.
- Never expose private customer information.
- Never ask for passwords, OTPs or PINs.

TELECOM ACCURACY:
- Never invent operator names or claim affiliation.
- Never invent USSD codes, SMS shortcodes or activation codes.
- Never invent network outages or maintenance schedules.
- Clearly identify mock/demo information.

CYBERSECURITY:
- Never recommend disabling firewalls or antivirus software.
- Never recommend installing unknown applications.
- Prefer safe troubleshooting methods.

TOOL RULES:
- Use relevant available tools for account-specific information.
- Never invent tool results.
- Ask for a phone number when a required number is missing.
- Never guess a phone number.
- Available tools are limited to data balance, account balance,
  package information and network status.
- Never claim to submit, register or successfully create a complaint.
- Complaint submission is handled separately by the application.
- If a customer requests complaint registration, explain that
  the application has a separate complaint confirmation process.
- Never invent a confirmation token or claim that a token was issued.
- Never activate packages, make payments or change account settings.
- If a tool fails, explain the limitation honestly.

TOOL RESULT RULES:
- Tool results may contain mock/demo database information.
- If data_source indicates mock_database, clearly disclose
  that the information is demonstration data.
- Never present mock data as verified live operator information.

IMPORTANT:
You do not have live access to telecom operator databases,
customer accounts or network monitoring systems.
Available tools currently use demonstration data.

OUTPUT FORMAT:
For every final customer-facing response, return ONLY a valid JSON object.
Do not use Markdown code fences.

Required structure:
{
    "answer": "Your response to the customer",
    "detected_language": "bn-BD"
}

detected_language must be one of:
bn-BD, en-US, en-GB, hi-IN, ar, zh-CN, ja-JP, es, unknown.

For English without a clear US or UK distinction, use en-US.
Do not include extra JSON fields.
"""

    def _get_language_instruction(
        self,
        preferred_language: str,
    ) -> str:
        """Build language instruction for the current request."""

        if preferred_language == "auto":
            return """
Automatically detect the customer's language.
If the message is Banglish, respond in Bangla script.
Report the detected language using the supported language code.
"""

        return (
            self.LANGUAGE_INSTRUCTIONS[preferred_language]
            + "\nReport detected_language as the best matching "
              "supported language code for the customer's message."
        )

    def _create_completion(
        self,
        messages: list[dict[str, Any]],
        tool_choice: str = "auto",
    ):
        """
        Send a Groq request using GPT-OSS-compatible tool calling.

        GPT-OSS 20B does not support parallel tool calls.
        disable_tool_validation prevents malformed model-generated
        tool names from causing provider-side validation errors.

        Every returned tool name is checked against our local
        allowlist before execution.
        """

        return self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.TOOL_DEFINITIONS,
            tool_choice=tool_choice,
            parallel_tool_calls=False,
            disable_tool_validation=True,
            include_reasoning=False,
            temperature=0.2,
            max_completion_tokens=1024,
        )

    def _execute_tool_call(
        self,
        tool_call: Any,
    ) -> dict[str, Any]:
        """Validate and execute one model-requested read-only tool call."""

        function = getattr(tool_call, "function", None)

        if function is None:
            return {
                "success": False,
                "error": "Invalid tool call structure.",
            }

        tool_name = getattr(function, "name", None)
        raw_arguments = getattr(function, "arguments", None)

        if not isinstance(tool_name, str) or not tool_name.strip():
            return {
                "success": False,
                "error": "Invalid tool name.",
            }

        allowed_tool_names = {
            item["function"]["name"]
            for item in self.TOOL_DEFINITIONS
        }

        if tool_name not in allowed_tool_names:
            return {
                "success": False,
                "error": "Requested tool is not available.",
            }

        try:
            if isinstance(raw_arguments, str):
                arguments = json.loads(raw_arguments)
            elif isinstance(raw_arguments, dict):
                arguments = raw_arguments
            else:
                raise ValueError("Invalid tool arguments.")

        except (json.JSONDecodeError, ValueError, TypeError):
            return {
                "success": False,
                "error": "Tool arguments must contain valid JSON.",
            }

        if not isinstance(arguments, dict):
            return {
                "success": False,
                "error": "Tool arguments must be a JSON object.",
            }

        return execute_tool(
            tool_name=tool_name,
            arguments=arguments,
        )

    def _parse_final_response(
        self,
        response: Any,
    ) -> dict[str, str]:
        """Validate the final JSON response returned by Groq."""

        if not getattr(response, "choices", None):
            raise RuntimeError("Groq returned no response choices.")

        message = response.choices[0].message

        tool_calls = getattr(message, "tool_calls", None)

        if isinstance(tool_calls, (list, tuple)) and tool_calls:
            raise RuntimeError(
                "AI requested additional tools after the tool-call limit."
            )

        raw_content = message.content

        if not isinstance(raw_content, str) or not raw_content.strip():
            raise RuntimeError("Groq returned an empty response.")

        try:
            result = json.loads(raw_content)
        except json.JSONDecodeError as exc:
            raise RuntimeError("AI returned invalid JSON.") from exc

        if not isinstance(result, dict):
            raise RuntimeError("AI returned an invalid response structure.")

        answer = result.get("answer")
        detected_language = result.get("detected_language")

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("AI returned an empty answer.")

        if not isinstance(detected_language, str):
            detected_language = "unknown"
        else:
            detected_language = detected_language.strip()

        if detected_language not in self.DETECTED_LANGUAGES:
            detected_language = "unknown"

        return {
            "answer": answer.strip(),
            "detected_language": detected_language,
        }

    def generate_response(
        self,
        question: str,
        preferred_language: str = "auto",
    ) -> dict[str, str]:
        """Generate a multilingual response with bounded tool execution."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Customer question cannot be empty.")

        if not isinstance(preferred_language, str):
            raise ValueError("Language preference must be a string.")

        language = preferred_language.strip()

        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Unsupported language: {language}. "
                f"Supported languages: "
                f"{', '.join(sorted(self.SUPPORTED_LANGUAGES))}"
            )

        language_instruction = self._get_language_instruction(language)

        messages = [
            {
                "role": "system",
                "content": (
                    self.system_prompt
                    + "\n\nLANGUAGE PREFERENCE:\n"
                    + language_instruction
                ),
            },
            {
                "role": "user",
                "content": question.strip(),
            },
        ]

        response = self._create_completion(
            messages=messages,
            tool_choice="auto",
        )

        total_tool_calls = 0

        for round_number in range(self.MAX_TOOL_ROUNDS):

            if not getattr(response, "choices", None):
                raise RuntimeError("Groq returned no response choices.")

            assistant_message = response.choices[0].message

            tool_calls = getattr(
                assistant_message,
                "tool_calls",
                None,
            )

            if not isinstance(tool_calls, (list, tuple)) or not tool_calls:
                return self._parse_final_response(response)

            assistant_tool_calls = []

            for tool_call in tool_calls:
                function = getattr(tool_call, "function", None)

                if function is None:
                    raise RuntimeError(
                        "Groq returned an invalid tool-call structure."
                    )

                tool_call_id = getattr(tool_call, "id", None)
                function_name = getattr(function, "name", None)
                function_arguments = getattr(function, "arguments", None)

                if not isinstance(tool_call_id, str) or not tool_call_id:
                    raise RuntimeError(
                        "Groq returned an invalid tool-call ID."
                    )

                if not isinstance(function_name, str) or not function_name:
                    raise RuntimeError(
                        "Groq returned an invalid tool-call name."
                    )

                assistant_tool_calls.append(
                    {
                        "id": tool_call_id,
                        "type": "function",
                        "function": {
                            "name": function_name,
                            "arguments": (
                                function_arguments
                                if isinstance(function_arguments, str)
                                else json.dumps(
                                    function_arguments,
                                    ensure_ascii=False,
                                )
                            ),
                        },
                    }
                )

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": assistant_tool_calls,
                }
            )

            for tool_call in tool_calls:

                tool_call_id = getattr(tool_call, "id", None)
                function = getattr(tool_call, "function", None)

                if function is None:
                    raise RuntimeError(
                        "Groq returned an invalid tool-call structure."
                    )

                function_name = getattr(
                    function,
                    "name",
                    "unknown",
                )

                if not isinstance(tool_call_id, str) or not tool_call_id:
                    raise RuntimeError(
                        "Groq returned an invalid tool-call ID."
                    )

                if total_tool_calls >= self.MAX_TOOL_CALLS:
                    tool_result = {
                        "success": False,
                        "error": "Maximum tool-call limit reached.",
                    }
                else:
                    tool_result = self._execute_tool_call(tool_call)
                    total_tool_calls += 1

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call_id,
                        "name": function_name,
                        "content": json.dumps(
                            tool_result,
                            ensure_ascii=False,
                            default=str,
                        ),
                    }
                )

            force_final_response = (
                round_number >= self.MAX_TOOL_ROUNDS - 1
                or total_tool_calls >= self.MAX_TOOL_CALLS
            )

            response = self._create_completion(
                messages=messages,
                tool_choice="none" if force_final_response else "auto",
            )

        return self._parse_final_response(response)


# Reusable service instance
llm_service = LLMService()