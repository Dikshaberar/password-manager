import random
import string


def generate_password(
    length: int = 16,
    use_uppercase: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True
) -> str:

    # Build the character pool based on what the user wants
    chars = string.ascii_lowercase  # always included

    if use_uppercase:
        chars += string.ascii_uppercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += "!@#$%^&*()-_=+[]{}|;:,.<>?"

    if len(chars) == 0:
        raise ValueError("At least one character type must be selected.")

    # secrets module is better for passwords but random.SystemRandom()
    # also uses OS-level randomness — cryptographically secure
    rng = random.SystemRandom()

    # Build the password but guarantee at least one char from each
    # selected group — otherwise you might get a password with no digits
    # even though digits were requested
    password = []

    password.append(rng.choice(string.ascii_lowercase))

    if use_uppercase:
        password.append(rng.choice(string.ascii_uppercase))
    if use_digits:
        password.append(rng.choice(string.digits))
    if use_symbols:
        password.append(rng.choice("!@#$%^&*()-_=+[]{}|;:,.<>?"))

    # Fill the rest randomly from the full pool
    while len(password) < length:
        password.append(rng.choice(chars))

    # Shuffle so the guaranteed chars aren't always at the start
    rng.shuffle(password)

    return "".join(password)


def check_strength(password: str) -> str:
    # Rough strength check — not perfect but good enough for feedback
    score = 0

    if len(password) >= 8:
        score += 1
    if len(password) >= 16:
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?" for c in password):
        score += 1

    if score <= 2:
        return "Weak"
    elif score == 3:
        return "Medium"
    elif score == 4:
        return "Strong"
    else:
        return "Very Strong"