"""
Environment variables:
    APP_VERSION   Application version shown by / and /version (default: 1.0.0)
    PORT          Flask listening port (default: 5000)
    REDIS_HOST    Redis hostname (default: redis-db)
    REDIS_PORT    Redis port (default: 6379)
    REDIS_KEY     Redis key used by /redis (default: docker:message)
    REDIS_VALUE   Value written by /redis (default: Hello from Python!)
"""

import os

from flask import Flask, jsonify

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
PORT = int(os.getenv("PORT", "5000"))
REDIS_HOST = os.getenv("REDIS_HOST", "redis-db")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_KEY = os.getenv("REDIS_KEY", "docker:message")
REDIS_VALUE = os.getenv("REDIS_VALUE", "Hello from Python!")


@app.get("/")
def home():
    """Basic application information."""
    return jsonify(
        message="Hello from Docker!",
        application="Docker Day 2 and Day 3 Training",
        version=APP_VERSION,
        endpoints=["/", "/health", "/version", "/redis"],
    )


@app.get("/health")
def health():
    """Simple application health check; does not require Redis."""
    return jsonify(status="healthy", version=APP_VERSION), 200


@app.get("/version")
def version():
    """Return the version supplied through APP_VERSION."""
    return jsonify(version=APP_VERSION)


@app.get("/redis")
def redis_demo():
    """
    Day 3 exercise: write a value to Redis and read it back.

    Redis is imported inside this route so the app can still run for the
    Day 2 Flask-only exercise when the redis Python package is not installed.
    """
    try:
        import redis
    except ImportError:
        return jsonify(
            status="error",
            message="The Redis Python package is not installed.",
            fix="Add redis to requirements.txt and rebuild the image.",
        ), 503

    try:
        client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )
        client.set(REDIS_KEY, REDIS_VALUE)
        value = client.get(REDIS_KEY)

        return jsonify(
            status="connected",
            redis_host=REDIS_HOST,
            redis_port=REDIS_PORT,
            key=REDIS_KEY,
            value=value,
        ), 200

    except redis.RedisError as exc:
        app.logger.exception("Could not communicate with Redis")
        return jsonify(
            status="error",
            message="Could not connect to or communicate with Redis.",
            redis_host=REDIS_HOST,
            redis_port=REDIS_PORT,
            detail=str(exc),
        ), 503


if __name__ == "__main__":
    # Listen on all container interfaces so Docker port publishing can reach it.
    app.run(host="0.0.0.0", port=PORT)
