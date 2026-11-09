"""Bounded presentation-only cache. Never used by recommendation models."""
import asyncio
from collections import OrderedDict
import re
from time import monotonic

import httpx


class ArtworkCache:
    def __init__(self, client, *, wait_seconds=0.6, clock=monotonic):
        self.client = client
        self.wait_seconds = wait_seconds
        self.clock = clock
        self.entries = OrderedDict()
        self.pending = {}

    async def get(self, source_id):
        if not re.fullmatch(r'[0-9]{1,10}', source_id):
            return None
        entry = self.entries.get(source_id)
        if entry and entry[0] > self.clock():
            self.entries.move_to_end(source_id)
            return entry[1]
        self.entries.pop(source_id, None)
        task = self.pending.get(source_id)
        if task is None:
            if len(self.pending) >= 4:
                return None
            task = asyncio.create_task(self._load(source_id))
            self.pending[source_id] = task
        try:
            return await asyncio.wait_for(asyncio.shield(task), self.wait_seconds)
        except asyncio.TimeoutError:
            return None  # Keep bounded background fetch alive for the next visit.

    async def _load(self, source_id):
        body = None
        try:
            async with asyncio.timeout(4):
                async with self.client.stream('GET', f'https://shared.steamstatic.com/store_item_assets/steam/apps/{source_id}/header.jpg') as response:
                    if response.status_code == 200 and response.headers.get('content-type', '').split(';')[0].strip() == 'image/jpeg':
                        data = bytearray()
                        async for chunk in response.aiter_bytes():
                            data.extend(chunk)
                            if len(data) > 512 * 1024:
                                break
                        else:
                            if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
                                body = bytes(data)
        except (httpx.HTTPError, TimeoutError):
            pass
        finally:
            self.pending.pop(source_id, None)
        self.entries[source_id] = (self.clock() + (3600 if body else 30), body)
        self.entries.move_to_end(source_id)
        while len(self.entries) > 32:
            self.entries.popitem(last=False)
        return body

    async def close(self):
        tasks = list(self.pending.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
