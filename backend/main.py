from datetime import date
from decimal import Decimal, InvalidOperation
import json
import logging
from pathlib import Path
import re
import shutil
import time
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import GENERATED_DIR, TEMP_DIR, UPLOAD_DIR
from image_generation_service import STYLE_LABELS, image_generation_service
from logging_config import setup_logging
from mysql_service import mysql_service


setup_logging()
logger = logging.getLogger("ownly.api")
app = FastAPI(title="Ownly Local API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
app.mount("/generated", StaticFiles(directory=str(GENERATED_DIR)), name="generated")
app.mount("/temp", StaticFiles(directory=str(TEMP_DIR)), name="temp")


class ItemUpdateRequest(BaseModel):
    name: str
    purchase_date: Optional[str] = None
    amount: Optional[str] = None
    extra_info: Optional[str] = None
    story: Optional[str] = None
    purchase_source: Optional[str] = None


class AuthRequest(BaseModel):
    email: str
    password: str


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "request method=%s path=%s status=%s duration_ms=%.1f",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.exception(
            "request failed method=%s path=%s duration_ms=%.1f",
            request.method,
            request.url.path,
            elapsed_ms,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": f"服务端异常：{exc}"},
        )


@app.exception_handler(Exception)
async def handle_unexpected_exception(request: Request, exc: Exception):
    logger.exception("unhandled exception path=%s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": f"服务端异常：{exc}"},
    )


@app.on_event("startup")
def startup():
    logger.info("Ownly backend starting")
    mysql_service.initialize_database()
    logger.info(
        "Ownly storage ready uploads=%s generated=%s temp=%s",
        UPLOAD_DIR,
        GENERATED_DIR,
        TEMP_DIR,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/items")
def list_items():
    logger.info("list items")
    return {
        "items": mysql_service.list_items(),
        "summary": mysql_service.get_summary(),
    }


@app.post("/api/auth/register")
def register(payload: AuthRequest):
    email = normalize_text(payload.email)
    if not email:
        raise HTTPException(status_code=400, detail="邮箱不能为空")
    user = mysql_service.create_or_update_user(email, payload.password or "")
    logger.info("registered local user id=%s email=%s", user["id"], email)
    return {"ok": True, "user": user}


@app.post("/api/auth/login")
def login(payload: AuthRequest):
    email = normalize_text(payload.email)
    if not email:
        raise HTTPException(status_code=400, detail="邮箱不能为空")
    user = mysql_service.find_user_by_email(email)
    logger.info("development login email=%s found=%s", email, bool(user))
    return {"ok": True, "user": user or {"email": email}}


@app.put("/api/items/{item_id}")
def update_item(item_id: int, payload: ItemUpdateRequest):
    cleaned_name = payload.name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=400, detail="物品名称不能为空")

    parsed_date = parse_purchase_date(payload.purchase_date)
    parsed_amount = parse_amount(payload.amount)
    updated = mysql_service.update_item(
        item_id=item_id,
        name=cleaned_name,
        purchase_date=parsed_date,
        amount=parsed_amount,
        extra_info=normalize_text(payload.extra_info),
        story=normalize_text(payload.story) or normalize_text(payload.extra_info),
        purchase_source=normalize_text(payload.purchase_source),
    )
    if not updated:
        raise HTTPException(status_code=404, detail="物品不存在")

    logger.info("updated item via api id=%s name=%s", item_id, cleaned_name)
    return {
        "item": mysql_service.get_item(item_id),
        "summary": mysql_service.get_summary(),
    }


@app.delete("/api/items/{item_id}")
def delete_item(item_id: int):
    image_paths = mysql_service.delete_item(item_id)
    if image_paths is None:
        raise HTTPException(status_code=404, detail="物品不存在")

    removed = []
    for public_path in set(path for path in image_paths.values() if path):
        file_path = public_image_path_to_file(public_path)
        if file_path:
            remove_file(file_path)
            removed.append(public_path)

    logger.info("deleted item via api id=%s removed_images=%s", item_id, removed)
    return {
        "ok": True,
        "summary": mysql_service.get_summary(),
    }


@app.post("/api/items/generation-sessions")
async def create_generation_session(
    name: str = Form(...),
    purchase_date: str = Form(None),
    amount: str = Form(None),
    style: str = Form("beads"),
    extra_info: str = Form(None),
    story: str = Form(None),
    purchase_source: str = Form(None),
    hall_id: str = Form(None),
    space_id: str = Form(None),
    image: UploadFile = File(None),
):
    style = "beads"
    cleaned_name = validate_item_input(name, purchase_date, amount, style, image)
    session_id = uuid4().hex
    logger.info("create generation session id=%s name=%s style=%s", session_id, cleaned_name, style)
    source_image = await save_uploaded_image(
        directory=TEMP_DIR,
        public_prefix="/temp",
        file_key=f"{session_id}_source",
        item_name=cleaned_name,
        image=image,
    )
    session = {
        "id": session_id,
        "name": cleaned_name,
        "purchase_date": purchase_date or None,
        "amount": amount or None,
        "extra_info": normalize_text(extra_info),
        "story": normalize_text(story) or normalize_text(extra_info),
        "purchase_source": normalize_text(purchase_source),
        "hall_id": normalize_text(hall_id),
        "space_id": normalize_text(space_id),
        "style": style,
        "source_image_path": source_image["public_path"],
        "source_image_file": str(source_image["file_path"]),
        "generated_image_path": None,
        "generated_image_file": None,
        "generation_prompt": None,
    }
    try:
        session = generate_preview_for_session(session)
        save_session(session)
    except Exception:
        logger.exception("generation session failed id=%s name=%s", session_id, cleaned_name)
        remove_file(source_image["file_path"])
        raise
    logger.info(
        "generation session ready id=%s source=%s generated=%s",
        session_id,
        session["source_image_path"],
        session["generated_image_path"],
    )
    return {"session": public_session(session)}


@app.post("/api/items/generation-sessions/{session_id}/regenerate")
def regenerate_generation_session(session_id: str):
    session = load_session(session_id)
    logger.info("regenerate session id=%s name=%s style=%s", session_id, session["name"], session["style"])
    remove_file(session.get("generated_image_file"))
    session["generated_image_path"] = None
    session["generated_image_file"] = None
    save_session(session)
    session = generate_preview_for_session(session)
    save_session(session)
    logger.info("regenerate session ready id=%s generated=%s", session_id, session["generated_image_path"])
    return {"session": public_session(session)}


@app.post("/api/items/generation-sessions/{session_id}/confirm")
def confirm_generation_session(session_id: str):
    session = load_session(session_id)
    if not session.get("generated_image_file"):
        raise HTTPException(status_code=400, detail="请先生成图片")

    parsed_date = parse_purchase_date(session.get("purchase_date"))
    parsed_amount = parse_amount(session.get("amount"))
    item_id = mysql_service.create_item(
        session["name"],
        parsed_date,
        parsed_amount,
        session.get("extra_info"),
        session.get("style"),
        "succeeded",
        story=session.get("story"),
        purchase_source=session.get("purchase_source"),
        hall_id=session.get("hall_id"),
        space_id=session.get("space_id"),
    )

    source = move_confirmed_image(
        item_id,
        session["name"],
        Path(session["source_image_file"]),
        UPLOAD_DIR,
        "/uploads",
        "source",
    )
    generated = move_confirmed_image(
        item_id,
        session["name"],
        Path(session["generated_image_file"]),
        GENERATED_DIR,
        "/generated",
        session.get("style") or "generated",
    )
    mysql_service.update_item_images(
        item_id,
        source_image_path=source,
        generated_image_path=generated,
        generation_status="succeeded",
        generation_prompt=session.get("generation_prompt"),
    )
    cleanup_session(session_id, session)
    logger.info(
        "confirmed session id=%s item_id=%s source=%s generated=%s",
        session_id,
        item_id,
        source,
        generated,
    )
    return {
        "item": mysql_service.get_item(item_id),
        "summary": mysql_service.get_summary(),
    }


@app.delete("/api/items/generation-sessions/{session_id}")
def discard_generation_session(session_id: str):
    session = load_session(session_id)
    cleanup_session(session_id, session)
    logger.info("discarded session id=%s", session_id)
    return {"ok": True}


def parse_purchase_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="购买日期格式应为 YYYY-MM-DD") from exc


def parse_amount(value):
    if value in (None, ""):
        return None
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise HTTPException(status_code=400, detail="金额格式不正确") from exc
    if amount < 0:
        raise HTTPException(status_code=400, detail="金额不能为负数")
    return amount


def normalize_text(value):
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def validate_item_input(name, purchase_date, amount, style, image):
    cleaned_name = name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=400, detail="物品名称不能为空")
    parse_purchase_date(purchase_date)
    parse_amount(amount)
    if style not in STYLE_LABELS:
        raise HTTPException(status_code=400, detail="生成风格只支持拼豆风")
    if not image or not image.filename:
        raise HTTPException(status_code=400, detail="请上传物品图片")
    return cleaned_name


async def save_uploaded_image(directory, public_prefix, file_key, item_name, image):
    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片文件")

    original_suffix = Path(image.filename).suffix.lower() or ".jpg"
    safe_name = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", item_name).strip("_") or "item"
    filename = f"{file_key}_{safe_name}{original_suffix}"
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / filename

    content = await image.read()
    if not content:
        raise HTTPException(status_code=400, detail="图片文件不能为空")
    target.write_bytes(content)
    logger.info("saved uploaded image public_path=%s file_path=%s size=%s", f"{public_prefix}/{filename}", target, len(content))

    return {
        "public_path": f"{public_prefix}/{filename}",
        "file_path": target,
    }


def generate_preview_for_session(session):
    logger.info("generate preview id=%s name=%s style=%s", session["id"], session["name"], session["style"])
    generated = image_generation_service.generate_item_image(
        image_key=session["id"],
        item_name=session["name"],
        source_image_file=session["source_image_file"],
        style=session["style"],
        output_dir=TEMP_DIR,
        public_prefix="/temp",
    )
    session["generated_image_path"] = generated["path"]
    session["generated_image_file"] = str(public_path_to_temp_file(generated["path"]))
    session["generation_prompt"] = generated["prompt"]
    return session


def session_file(session_id):
    return TEMP_DIR / f"{session_id}.json"


def save_session(session):
    session_file(session["id"]).write_text(json.dumps(session, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("saved session file id=%s path=%s", session["id"], session_file(session["id"]))


def load_session(session_id):
    path = session_file(session_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="生成会话不存在或已过期")
    return json.loads(path.read_text(encoding="utf-8"))


def public_session(session):
    return {
        "id": session["id"],
        "name": session["name"],
        "purchase_date": session.get("purchase_date"),
        "amount": session.get("amount"),
        "extra_info": session.get("extra_info"),
        "story": session.get("story"),
        "purchase_source": session.get("purchase_source"),
        "hall_id": session.get("hall_id"),
        "space_id": session.get("space_id"),
        "style": session.get("style"),
        "source_image_path": session.get("source_image_path"),
        "generated_image_path": session.get("generated_image_path"),
        "generation_prompt": session.get("generation_prompt"),
    }


def public_path_to_temp_file(public_path):
    filename = public_path.replace("/temp/", "", 1)
    return TEMP_DIR / filename


def public_image_path_to_file(public_path):
    if public_path.startswith("/uploads/"):
        return UPLOAD_DIR / public_path.replace("/uploads/", "", 1)
    if public_path.startswith("/generated/"):
        return GENERATED_DIR / public_path.replace("/generated/", "", 1)
    if public_path.startswith("/temp/"):
        return TEMP_DIR / public_path.replace("/temp/", "", 1)
    return None


def move_confirmed_image(item_id, item_name, source_file, target_dir, public_prefix, label):
    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = source_file.suffix or ".png"
    safe_name = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", item_name).strip("_") or "item"
    target = target_dir / f"{item_id}_{safe_name}_{label}{suffix}"
    shutil.copyfile(source_file, target)
    logger.info("copied confirmed image source=%s target=%s public_path=%s", source_file, target, f"{public_prefix}/{target.name}")
    return f"{public_prefix}/{target.name}"


def cleanup_session(session_id, session):
    remove_file(session.get("source_image_file"))
    remove_file(session.get("generated_image_file"))
    remove_file(session_file(session_id))


def remove_file(path):
    if not path:
        return
    file_path = Path(path)
    if file_path.exists() and file_path.is_file():
        file_path.unlink()
        logger.info("removed file path=%s", file_path)
