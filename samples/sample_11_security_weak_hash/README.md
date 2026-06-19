# Sample 11 — Security: Weak Password Hash

## Purpose
Adds `hash_password` using MD5 to hash passwords.

## Expected Finding Types
- **Security (weak crypto):** MD5 is fast and broken for password storage (no salt,
  brute-forceable). Fix: use a slow salted KDF (bcrypt/argon2/scrypt). Severity: high.

## Source Agents
`security_nebius`; Bandit (B324) should also flag the weak hash.
