
import os, httpx
from typing import Optional, Any
from upstash_redis import Redis as UpstashRedis
import psycopg

# ---------- KV ----------
def _kv_from_env():
    url = os.getenv("KV_REST_API_URL") or os.getenv("UPSTASH_REDIS_REST_URL")
    token = os.getenv("KV_REST_API_TOKEN") or os.getenv("UPSTASH_REDIS_REST_TOKEN")
    if not url or not token:
        raise RuntimeError("KV env missing: KV_REST_API_URL & KV_REST_API_TOKEN (hoặc UPSTASH_*)")
    return UpstashRedis(url=url, token=token)

class KVClient:
    def __init__(self):
        self.client = _kv_from_env()
    async def get(self, key: str): return await self.client.get(key)
    async def set(self, key: str, value: Any, ex: Optional[int]=None): return await self.client.set(key, value, ex=ex)
    async def lpush(self, key: str, *values: Any): return await self.client.lpush(key, *values)
    async def rpop(self, key: str): return await self.client.rpop(key)

kv = None
try:
    kv = KVClient()
except Exception:
    kv = None

# ---------- Postgres ----------
class PGClient:
    def __init__(self):
        self.url = os.getenv("POSTGRES_URL")
        if not self.url: raise RuntimeError("POSTGRES_URL missing")
    def connect(self): return psycopg.connect(self.url, autocommit=True)

try:
    pg = PGClient()
except Exception:
    pg = None

# ---------- Blob ----------
class BlobClient:
    def __init__(self):
        self.base = os.getenv("BLOB_BASE_URL", "https://api.vercel.com")
        self.token = os.getenv("BLOB_READ_WRITE_TOKEN")
        if not self.token:
            raise RuntimeError("BLOB_READ_WRITE_TOKEN missing")
        self.http = httpx.AsyncClient(timeout=60.0)

    async def upload_bytes(self, data: bytes, filename: str, content_type: str="application/octet-stream"):
        # 1) xin uploadUrl
        r = await self.http.post(f"{self.base}/v2/blob/upload",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"contentType": content_type})
        r.raise_for_status()
        upload_url = r.json().get("uploadUrl")
        # 2) PUT file
        r2 = await self.http.put(upload_url, content=data,
                headers={"Content-Type": content_type, "x-vercel-filename": filename})
        r2.raise_for_status()
        out = r2.json().get("url") or r2.json().get("pathname") or ""
        if out.startswith("/"):
            out = "https://blob.vercel-storage.com" + out
        return out

try:
    blob = BlobClient()
except Exception:
    blob = None
