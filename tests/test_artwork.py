import asyncio

import httpx

from backend.app.artwork import ArtworkCache, ArtworkResult

JPEG = b'\xff\xd8\xfftest\xff\xd9'
HIT = ArtworkResult(200, JPEG)
NOT_FOUND = ArtworkResult(404)
UNAVAILABLE = ArtworkResult(503)


def test_miss_hit_expiry_and_invalid_id():
    async def run():
        calls = []
        now = [0]
        async def handle(request):
            calls.append(request)
            return httpx.Response(200, content=JPEG, headers={'Content-Type': 'image/jpeg'})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client, clock=lambda: now[0])
            assert await cache.get('../secret') == NOT_FOUND
            assert await cache.get('https://evil') == NOT_FOUND
            assert await cache.get('440') == HIT
            assert await cache.get('440') == HIT
            assert len(calls) == 1
            assert str(calls[0].url) == 'https://shared.steamstatic.com/store_item_assets/steam/apps/440/header.jpg'
            now[0] = 3601
            assert await cache.get('440') == HIT
            assert len(calls) == 2
            await cache.close()
    asyncio.run(run())


def test_slow_fetch_is_shared_and_populates_after_fallback():
    async def run():
        release = asyncio.Event()
        calls = []
        async def handle(request):
            calls.append(request)
            await release.wait()
            return httpx.Response(200, content=JPEG, headers={'Content-Type': 'image/jpeg'})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client, wait_seconds=.01)
            assert await asyncio.gather(cache.get('440'), cache.get('440')) == [UNAVAILABLE, UNAVAILABLE]
            assert len(calls) == 1 and len(cache.pending) == 1
            release.set()
            await asyncio.gather(*cache.pending.values())
            assert await cache.get('440') == HIT
            await cache.close()
    asyncio.run(run())


def test_bad_responses_negative_cache_and_capacity():
    async def run():
        calls = []
        async def handle(request):
            calls.append(request)
            if request.url.host == 'wsrv.nl':
                return httpx.Response(404)
            n = request.url.path.split('/')[-2]
            if n == '1':
                raise httpx.ReadTimeout('test')
            return {'2': httpx.Response(302, headers={'Location': 'http://localhost/private'}),
                    '3': httpx.Response(200, content=b'<html>', headers={'Content-Type': 'text/html'}),
                    '4': httpx.Response(200, content=b'x' * (512 * 1024 + 1), headers={'Content-Type': 'image/jpeg'})}.get(n, httpx.Response(404))
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client)
            for n in range(1, 5):
                assert await cache.get(str(n)) == UNAVAILABLE
            for n in range(5, 41):
                assert await cache.get(str(n)) == NOT_FOUND
            assert len(cache.entries) == 32
            assert await cache.get('40') == NOT_FOUND
            assert len(calls) == 80
            await cache.close()
    asyncio.run(run())


def test_steam_connection_failure_recovers_with_cached_header():
    async def run():
        calls = []
        async def handle(request):
            calls.append(request)
            if request.url.host == 'shared.steamstatic.com':
                raise httpx.ConnectError('Connection reset', request=request)
            return httpx.Response(200, content=JPEG, headers={'Content-Type': 'image/jpeg'})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client)
            assert await cache.get('322330') == HIT
            assert await cache.get('322330') == HIT
            assert len(calls) == 2
            assert calls[1].url.host == 'wsrv.nl'
            assert calls[1].url.params['url'] == (
                'https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/322330/header.jpg'
            )
            await cache.close()
    asyncio.run(run())


def test_inflight_cap_and_shutdown():
    async def run():
        calls = []
        async def handle(request):
            calls.append(request)
            await asyncio.Event().wait()
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client, wait_seconds=.01)
            assert await asyncio.gather(*(cache.get(str(n)) for n in range(30))) == [UNAVAILABLE] * 30
            assert len(cache.pending) == 24
            assert len(calls) == 8
            await cache.close()
            assert not cache.pending
    asyncio.run(run())


def test_fetches_every_cover_on_a_catalog_page():
    async def run():
        release = asyncio.Event()
        async def handle(request):
            await release.wait()
            return httpx.Response(200, content=JPEG, headers={'Content-Type': 'image/jpeg'})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client)
            requests = asyncio.gather(*(cache.get(str(n)) for n in range(12)))
            await asyncio.sleep(0)
            assert len(cache.pending) == 12
            release.set()
            assert await requests == [HIT] * 12
            await cache.close()
    asyncio.run(run())


def test_http_route_cache_headers_and_fallback():
    from fastapi.testclient import TestClient
    from backend.app.main import create_app
    class FakeCache:
        async def get(self, source_id, revision=None):
            return {'440': HIT, '400': UNAVAILABLE}.get(source_id, NOT_FOUND)
    app = create_app()
    app.state.artwork = FakeCache()
    # No lifespan/DB needed: this presentation endpoint is independent of user data.
    client = TestClient(app)
    hit = client.get('/api/artwork/440')
    assert hit.status_code == 200 and hit.content == JPEG
    assert hit.headers['content-type'] == 'image/jpeg'
    assert hit.headers['cache-control'] == 'public, max-age=3600'
    assert hit.headers['x-content-type-options'] == 'nosniff'
    miss = client.get('/api/artwork/invalid')
    assert miss.status_code == 404 and miss.headers['cache-control'] == 'no-store'
    unavailable = client.get('/api/artwork/400')
    assert unavailable.status_code == 503
    assert unavailable.headers['cache-control'] == 'no-store'
    assert unavailable.headers['retry-after'] == '5'
