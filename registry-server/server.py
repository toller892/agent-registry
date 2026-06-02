from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from datetime import datetime
from tinydb import TinyDB, Query
from typing import Optional, Dict, Any
import os

app = FastAPI(title="Agent Decentralized Registry", version="1.0.1")
db = TinyDB("registry_db.json")
table = db.table("assets")

# 从环境变量读取认证 Token，不硬编码
REGISTRY_TOKEN = os.environ.get("REGISTRY_TOKEN", "")


class Metadata(BaseModel):
    display_name: str
    description: str
    author: str
    updated_at: Optional[str] = None


class RegistryEnvelope(BaseModel):
    path: str
    protocol_type: str
    metadata: Metadata
    spec: Dict[str, Any]


def verify_token(authorization: Optional[str] = Header(default=None)):
    if not REGISTRY_TOKEN:
        raise HTTPException(status_code=500, detail="Server misconfiguration: REGISTRY_TOKEN not set")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized: missing or malformed token")
    token = authorization[len("Bearer "):]
    if token != REGISTRY_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized: invalid token")
    return True


# --- 接口 1：上传/修改注册表项 (Create / Update) ---
@app.post("/api/v1/registry/register", dependencies=[Depends(verify_token)])
async def register_asset(item: RegistryEnvelope):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    Asset = Query()
    existing = table.get(Asset.path == item.path)
    item_dict = item.dict()

    if existing:
        item_dict["metadata"]["created_at"] = existing["metadata"].get(
            "created_at", existing["metadata"].get("updated_at", now)
        )
        item_dict["metadata"]["updated_at"] = now
        table.update(item_dict, Asset.path == item.path)
        return {"status": "success", "action": "updated", "path": item.path}
    else:
        item_dict["metadata"]["created_at"] = now
        item_dict["metadata"]["updated_at"] = now
        table.insert(item_dict)
        return {"status": "success", "action": "created", "path": item.path}


# --- 接口 2：查看最近更新 (Read List) ---
@app.get("/api/v1/registry/recent", dependencies=[Depends(verify_token)])
async def get_recent(limit: int = 10):
    all_items = table.all()
    sorted_items = sorted(
        all_items, key=lambda x: x["metadata"].get("updated_at", ""), reverse=True
    )
    return sorted_items[:limit]


# --- 接口 3：条件检索 (Read Search) ---
@app.get("/api/v1/registry/search", dependencies=[Depends(verify_token)])
async def search_assets(author: Optional[str] = None, path: Optional[str] = None):
    Asset = Query()
    if author and path:
        return table.search((Asset.metadata.author.search(author)) & (Asset.path == path))
    if author:
        return table.search(Asset.metadata.author.search(author))
    if path:
        res = table.get(Asset.path == path)
        return [res] if res else []
    return table.all()


# --- 接口 4：删除注册表项 (Delete) ---
@app.delete("/api/v1/registry/delete", dependencies=[Depends(verify_token)])
async def delete_asset(path: str):
    Asset = Query()
    existing = table.get(Asset.path == path)
    if not existing:
        raise HTTPException(status_code=404, detail="Asset path not found")
    table.remove(Asset.path == path)
    return {"status": "success", "action": "deleted", "path": path}


# 健康检查
@app.get("/health")
async def health():
    return {"status": "ok"}
