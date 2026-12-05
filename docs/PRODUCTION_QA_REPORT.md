Production QA Report
Project: Telecom Multilingual AI Customer Support Assistant
Environment: Render production
Date: 5 December 2026
Latest verified commit: `6fef20b`
Production URL: https://telecom-multilingual-ai-assistant-1.onrender.com
1. Scope
This report records the production checks performed after deploying Bangladesh phone-number validation and normalization, together with the complaint confirmation-token security workflow.
2. Service health
Check	Expected result	Observed result	Status
`GET /health`	HTTP 200 and healthy status	`{"status":"healthy","service":"Telecom Multilingual AI Assistant"}`	PASS
3. Functional checks
Test	Result	Status
Confirmation request using `+8801710000001`	HTTP 200; token issued	PASS
Complaint submission using international phone format	HTTP 200; stored phone normalized to `01710000001`; complaint reference `COMP-113BB9E9`	PASS
4. Complaint security regression tests
#	Scenario	Expected	Observed	Status
1	Invalid phone number `12345`	HTTP 400	HTTP 400	PASS
2	Replay the same confirmation token	HTTP 403	HTTP 403	PASS
3	Submit using a different phone number	HTTP 403	HTTP 403	PASS
4	Change complaint category after token issuance	HTTP 403	HTTP 403	PASS
5	Change complaint description after token issuance	HTTP 403	HTTP 403	PASS
6	Submit after the five-minute token expiry	HTTP 403	HTTP 403	PASS
Security regression result: 6/6 passed.
The successful token issuance and successful complaint submission above are additional functional checks; they are not counted in the six security regression tests.
5. Local automated tests
Latest recorded full test-suite result after the phone-validation changes:
152 passed
1 warning
Warning: non-blocking Starlette TestClient/httpx deprecation warning.
6. Security implementation notes
Bangladesh phone numbers are validated and normalized.
Local and supported international forms normalize to the local `01XXXXXXXXX` format.
Confirmation tokens expire after five minutes.
Only the SHA-256 hash of the original token is stored.
Token consumption uses a conditional database delete to enforce atomic single-use behavior.
Complaint creation and token consumption are committed within the API transaction.
Complaint creation is not exposed as an LLM tool; the model has only the four configured read-only tools.
7. Observations / known limitations
Some expected HTTP 400/403 responses appear as `Undocumented` in Swagger and use a generic `HTTP_ERROR` response body. This is an API documentation improvement item; the observed rejection behavior was correct.
This report documents selected production regression checks. It is not a complete security audit, penetration test, load test, or compliance assessment.
Telecom customer, package, and network data are mock/demo data. No live operator backend integration was tested.
Broader multilingual production QA remains a separate task.
8. Conclusion
The deployed production service was healthy, successful complaint submission was verified, and all six tested complaint security regression scenarios produced their expected HTTP status codes. The phone normalization test also confirmed that the international Bangladesh format was stored in normalized local format.
