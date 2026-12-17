# app/messaging/topics.py
# Redis channel names (kept identical to the Flask service)

# Incoming work requests (FastAPI subscriber listens here)
GENERATE_CHANNEL = "generate-hero-channel"

# Outgoing notifications
COMPLETION_CHANNEL = "flask-completion-channel"  # user/book completion
PUBLIC_COMPLETION_CHANNEL = "public-hero-completion-channel"  # public text completion

# Error reporting back to NestJS
ERROR_CHANNEL = "flask-nest-error-channel"
