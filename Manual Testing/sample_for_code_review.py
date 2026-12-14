"""
Sample module for manually testing Code_reviewer_158.

This file intentionally contains a few review findings:
- A hardcoded placeholder secret (security)
- Missing type hints on public functions
- A mutable default argument
- A broad exception handler
- A function with no docstring
"""

API_KEY = "sk_test_DO_NOT_USE_this_is_a_fake_key_12345"


def calculate_total(items=[]):
    total = 0
    for item in items:
        total += item
    return total


def fetch_user(user_id):
    try:
        # Simulated lookup; no network request is made.
        users = {"1": "Pranav", "2": "Aarav"}
        return users[user_id]
    except:
        return "User not found"


def format_greeting(name):
    return "Hello, " + name + "!"


if __name__ == "__main__":
    print(calculate_total([10, 20, 30]))
    print(fetch_user("1"))
    print(format_greeting("Reviewer"))
