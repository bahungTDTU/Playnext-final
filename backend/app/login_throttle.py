"""Single-process login limiter, reserved before password verification.

Count every attempt before password hashing. The caller must return a generic
429 with Retry-After when check() returns a positive number. Never trust a
forwarded client address without an explicitly configured trusted proxy.
"""
from dataclasses import dataclass
import hashlib
import hmac
import math
import secrets
import threading
import time


@dataclass(frozen=True)
class LoginLimits:
    window_seconds: int = 60
    pair_attempts: int = 5
    account_attempts: int = 10
    peer_attempts: int = 30
    max_buckets: int = 4096


class LoginThrottle:
    def __init__(self, limits=LoginLimits(), *, clock=time.monotonic):
        if any(type(v) is not int or v <= 0 for v in vars(limits).values()) or limits.max_buckets < 3:
            raise ValueError('Positive integer limits and at least three buckets required')
        self.limits = limits
        self._clock = clock
        self._salt = secrets.token_bytes(32)
        self._buckets = {}
        self._lock = threading.Lock()

    def _key(self, kind, *parts):
        # Length framing avoids ambiguity without retaining raw email/IP values.
        value = kind + ''.join(f'{len(p)}:{p}' for p in parts)
        return hmac.new(self._salt, value.encode('utf-8'), hashlib.sha256).digest()

    def check(self, email, peer):
        """Atomically reserve an attempt or return integer Retry-After seconds.

        A rejection does not extend expiry. At capacity, new buckets fail closed
        until the earliest expiry; active keys are never evicted by random emails.
        In-memory state is per-process and resets on restart, not distributed.
        """
        email, peer = email.strip().casefold(), peer or 'unknown-peer'
        limits = self.limits
        keys = [(self._key('pair', email, peer), limits.pair_attempts),
                (self._key('account', email), limits.account_attempts),
                (self._key('peer', peer), limits.peer_attempts)]
        with self._lock:
            now = self._clock()
            self._buckets = {key: row for key, row in self._buckets.items() if row[0] > now}
            blocked = [self._buckets[key][0] for key, cap in keys
                       if key in self._buckets and self._buckets[key][1] >= cap]
            if blocked:
                return max(1, math.ceil(max(blocked) - now))
            missing = sum(key not in self._buckets for key, _ in keys)
            if len(self._buckets) + missing > limits.max_buckets:
                return max(1, math.ceil(min(row[0] for row in self._buckets.values()) - now))
            for key, _ in keys:
                expires, count = self._buckets.get(key, (now + limits.window_seconds, 0))
                self._buckets[key] = (expires, count + 1)
            return 0
