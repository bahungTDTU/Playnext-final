import asyncio

import httpx

from backend.app.artwork import ArtworkCache

JPEG = b'\xff\xd8\xfftest\xff\xd9'


def test_miss_hit_expiry_and_invalid_id():
    async def run():
        calls = []
        now = [0]
        async def handle(request):
            calls.append(request)
            return httpx.Response(200, content=JPEG, headers={'Content-Type': 'image/jpeg'})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client, clock=lambda: now[0])
            assert await cache.get('../secret') is None
            assert await cache.get('https://evil') is None
            assert await cache.get('440') == JPEG
            assert await cache.get('440') == JPEG
            assert len(calls) == 1
            assert str(calls[0].url) == 'https://shared.steamstatic.com/store_item_assets/steam/apps/440/header.jpg'
            now[0] = 3601
            assert await cache.get('440') == JPEG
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
            assert await asyncio.gather(cache.get('440'), cache.get('440')) == [None, None]
            assert len(calls) == 1 and len(cache.pending) == 1
            release.set()
            await asyncio.gather(*cache.pending.values())
            assert await cache.get('440') == JPEG
            await cache.close()
    asyncio.run(run())


def test_bad_responses_negative_cache_and_capacity():
    async def run():
        calls = []
        async def handle(request):
            calls.append(request)
            n = request.url.path.split('/')[-2]
            if n == '1':
                raise httpx.ReadTimeout('test')
            return {'2': httpx.Response(302, headers={'Location': 'http://localhost/private'}),
                    '3': httpx.Response(200, content=b'<html>', headers={'Content-Type': 'text/html'}),
                    '4': httpx.Response(200, content=b'x' * (512 * 1024 + 1), headers={'Content-Type': 'image/jpeg'})}.get(n, httpx.Response(404))
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client)
            for n in range(1, 41):
                assert await cache.get(str(n)) is None
            assert len(cache.entries) == 32
            assert await cache.get('40') is None
            assert len(calls) == 40
            await cache.close()
    asyncio.run(run())


def test_inflight_cap_and_shutdown():
    async def run():
        async def handle(request):
            await asyncio.Event().wait()
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            cache = ArtworkCache(client, wait_seconds=.01)
            assert await asyncio.gather(*(cache.get(str(n)) for n in range(8))) == [None] * 8
            assert len(cache.pending) == 4
            await cache.close()
            assert not cache.pending
    asyncio.run(run())


def test_http_route_cache_headers_and_fallback():
    from fastapi.testclient import TestClient
    from backend.app.main import create_app
    class FakeCache:
        async def get(self, source_id):
            return JPEG if source_id == '440' else None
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
