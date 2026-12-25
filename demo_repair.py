"""Shows the repair path without an API key: the first reply is deliberately bad."""
from main import extract

replies = iter([
    '{"category": "money", "priority": "high"}',
    '{"category": "billing", "priority": 4, "summary": "Charged twice, wants refund"}',
])

print(extract("I was charged twice", call=lambda prompt: next(replies)))
