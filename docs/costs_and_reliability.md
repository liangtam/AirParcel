# Cost and Reliability

We implemented a middleware Kill Switch. By setting the Lambda Environment Variable `EMERGENCY_SHUTDOWN` to true, the API immediately returns `503 Service Unavailable` without invoking backend logic or database costs. This serves as our ultimate cost-control circuit breaker.

