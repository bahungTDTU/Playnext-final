from concurrent.futures import ThreadPoolExecutor
import pytest
from backend.app.login_throttle import LoginLimits, LoginThrottle


def test_limit_retry_and_exact_expiry_without_extending_lockout():
    clock=[100.0]
    limiter=LoginThrottle(clock=lambda:clock[0])
    assert [limiter.check('User@example.com','peer') for _ in range(5)]==[0]*5
    assert limiter.check('user@EXAMPLE.com','peer')==60
    clock[0]=159.1
    assert limiter.check('user@example.com','peer')==1
    clock[0]=160
    assert limiter.check('user@example.com','peer')==0


def test_rotating_peer_cannot_bypass_account_limit():
    limiter=LoginThrottle(clock=lambda:0)
    assert all(limiter.check('a@example.com',str(i))==0 for i in range(10))
    assert limiter.check('a@example.com','new')==60
    assert limiter.check('b@example.com','new')==0


def test_rotating_account_cannot_bypass_peer_limit():
    limiter=LoginThrottle(clock=lambda:0)
    assert all(limiter.check(f'{i}@example.com','peer')==0 for i in range(30))
    assert limiter.check('new@example.com','peer')==60


def test_full_capacity_does_not_evict_active_throttle_or_extend_expiry():
    clock=[0]
    limiter=LoginThrottle(LoginLimits(max_buckets=3),clock=lambda:clock[0])
    assert limiter.check('a@example.com','peer')==0
    for i in range(100):assert limiter.check(f'{i}@example.com','other')==60
    assert len(limiter._buckets)==3
    assert limiter.check('a@example.com','peer')==0
    clock[0]=60
    assert limiter.check('b@example.com','peer2')==0


def test_atomic_reservation_under_concurrent_attempts():
    limiter=LoginThrottle(clock=lambda:0)
    with ThreadPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(lambda _:limiter.check('a@example.com','peer'),range(100)))
    assert results.count(0)==5 and results.count(60)==95


def test_no_plain_identifiers_and_independent_process_state():
    first,second=LoginThrottle(clock=lambda:0),LoginThrottle(clock=lambda:0)
    for _ in range(5):assert first.check('secret@example.com','192.0.2.1')==0
    assert second.check('secret@example.com','192.0.2.1')==0
    assert 'secret' not in repr(first._buckets) and '192.0.2.1' not in repr(first._buckets)
    assert not set(first._buckets)&set(second._buckets)


@pytest.mark.parametrize('kwargs',[{'window_seconds':0},{'pair_attempts':-1},{'account_attempts':True},{'max_buckets':2},{'peer_attempts':1.5}])
def test_invalid_limits(kwargs):
    with pytest.raises(ValueError):LoginThrottle(LoginLimits(**kwargs))
