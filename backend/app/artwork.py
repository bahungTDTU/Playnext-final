"""Bounded presentation-only cache. Never used by recommendation models."""
import asyncio
from collections import OrderedDict
from dataclasses import dataclass
import logging
import re
from time import monotonic

import httpx


STEAM_ARTWORK_ROOT = 'https://shared.steamstatic.com/store_item_assets/steam/apps'
# Header revisions observed on the Steam store pages of the December discovery batch.
HEADER_REVISIONS = {
    '4824220': 'be20def0e7a94da0b6b512ed76841153554de996',
    '5575420': 'c7fae8e337b94a6baa5660b5c56bcd7fa675ecc6',
    '5401810': 'c4f4202eafe6c07aec58c440a013115b991ace27',
    '2262630': 'b5c24badf75380c16ae29ff8e5181dfcf256f6b4',
}
STEAM_FASTLY_ROOT = 'https://shared.fastly.steamstatic.com/store_item_assets/steam/apps'
ARTWORK_PROXY_URL = 'https://wsrv.nl/'
LOG = logging.getLogger('uvicorn.error.playnext.artwork')


@dataclass(frozen=True)
class ArtworkResult:
    status_code: int
    body: bytes | None = None


class ArtworkCache:
    def __init__(self, client, *, wait_seconds=20, clock=monotonic):
        self.client = client
        self.wait_seconds = wait_seconds
        self.clock = clock
        self.entries = OrderedDict()
        self.pending = {}
        self.download_slots = asyncio.Semaphore(8)

    async def get(self, source_id, revision=None) -> ArtworkResult:
        if not re.fullmatch(r'[0-9]{1,10}', source_id):
            return ArtworkResult(404)
        if revision:
            if not re.fullmatch(r'[0-9a-f]{40}',revision): return ArtworkResult(404)
            source_id = f'{source_id}/{revision}'
        entry = self.entries.get(source_id)
        if entry and entry[0] > self.clock():
            self.entries.move_to_end(source_id)
            return entry[1]
        self.entries.pop(source_id, None)
        task = self.pending.get(source_id)
        if task is None:
            if len(self.pending) >= 24:
                return ArtworkResult(503)
            task = asyncio.create_task(self._load(source_id))
            self.pending[source_id] = task
        try:
            return await asyncio.wait_for(asyncio.shield(task), self.wait_seconds)
        except asyncio.TimeoutError:
            return ArtworkResult(503)  # The download can still populate the cache.

    async def _fetch(self, url, *, timeout, params=None) -> ArtworkResult:
        try:
            async with asyncio.timeout(timeout):
                async with self.client.stream('GET', url, params=params, follow_redirects=False) as response:
                    if response.status_code in (404, 410):
                        return ArtworkResult(404)
                    mime = response.headers.get('content-type', '').split(';')[0].strip().lower()
                    if response.status_code != 200 or mime != 'image/jpeg':
                        return ArtworkResult(503)
                    data = bytearray()
                    async for chunk in response.aiter_bytes():
                        if len(data) + len(chunk) > 512 * 1024:
                            return ArtworkResult(503)
                        data.extend(chunk)
                    if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
                        return ArtworkResult(200, bytes(data))
        except (httpx.HTTPError, TimeoutError) as exc:
            LOG.debug('Artwork request to %s failed: %s', httpx.URL(url).host, type(exc).__name__)
        return ArtworkResult(503)

    async def _load(self, source_id) -> ArtworkResult:
        try:
            async with self.download_slots:
                revision = HEADER_REVISIONS.get(source_id)
                path = f'{source_id}/{revision}/header.jpg' if revision else f'{source_id}/header.jpg'
                direct = await self._fetch(f'{STEAM_ARTWORK_ROOT}/{path}', timeout=1.5)
                result = direct
                if direct.body is None:
                    result = await self._fetch(
                        ARTWORK_PROXY_URL,
                        timeout=8,
                        params={'url': f'{STEAM_FASTLY_ROOT}/{path}', 'output': 'jpg'},
                    )
                    if result.body is None:
                        if direct.status_code != 404 or result.status_code != 404:
                            result = ArtworkResult(503)
                        LOG.info('Artwork unavailable for Steam App ID %s: %d', source_id, result.status_code)
        finally:
            self.pending.pop(source_id, None)
        ttl = {200: 3600, 404: 30, 503: 5}[result.status_code]
        self.entries[source_id] = (self.clock() + ttl, result)
        self.entries.move_to_end(source_id)
        while len(self.entries) > 32:
            self.entries.popitem(last=False)
        return result

    async def close(self):
        tasks = list(self.pending.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
