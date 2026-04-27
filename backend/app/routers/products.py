from fastapi import APIRouter, HTTPException, status, Depends, Query, UploadFile, File
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from typing import Optional
import uuid
import os
import aiofiles

from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse, ProductListResponse, PaginationInfo
from app.core.database import get_db
from app.core.config import get_settings
from app.dependencies.auth import get_current_user, require_admin

router = APIRouter(prefix="/api/products", tags=["Products"])
settings = get_settings()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def serialize_product(doc: dict) -> ProductResponse:
    return ProductResponse(
        id=str(doc["_id"]),
        name=doc["name"],
        price=doc["price"],
        category=doc["category"],
        imageUrl=doc.get("imageUrl"),
        createdBy=str(doc.get("createdBy", "")),
        createdAt=doc.get("createdAt"),
        updatedAt=doc.get("updatedAt"),
    )


@router.get("", response_model=dict)
async def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
):
    db = get_db()
    query = {}

    if search:
        query["$text"] = {"$search": search}
    if category:
        query["category"] = {"$regex": category, "$options": "i"}

    skip = (page - 1) * limit
    total = await db["products"].count_documents(query)
    cursor = db["products"].find(query).skip(skip).limit(limit).sort("createdAt", -1)
    products = [serialize_product(doc) async for doc in cursor]

    return {
        "success": True,
        "data": ProductListResponse(
            products=products,
            pagination=PaginationInfo(page=page, limit=limit, total=total),
        ),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    admin: dict = Depends(require_admin),
):
    db = get_db()
    now = datetime.now(timezone.utc)
    product_id = str(uuid.uuid4())
    doc = {
        "_id": product_id,
        "name": payload.name,
        "price": payload.price,
        "category": payload.category,
        "imageUrl": None,
        "createdBy": admin["_id"],
        "createdAt": now,
        "updatedAt": now,
    }
    await db["products"].insert_one(doc)
    return {"success": True, "message": "Product created successfully", "id": product_id}


@router.get("/{product_id}")
async def get_product(
    product_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_db()
    doc = await db["products"].find_one({"_id": product_id})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return {"success": True, "data": serialize_product(doc)}


@router.put("/{product_id}")
async def update_product(
    product_id: str,
    payload: ProductUpdate,
    admin: dict = Depends(require_admin),
):
    db = get_db()
    doc = await db["products"].find_one({"_id": product_id})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")

    update_data["updatedAt"] = datetime.now(timezone.utc)
    await db["products"].update_one({"_id": product_id}, {"$set": update_data})
    return {"success": True, "message": "Product updated successfully"}


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    admin: dict = Depends(require_admin),
):
    db = get_db()
    result = await db["products"].delete_one({"_id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return None


@router.post("/{product_id}/image")
async def upload_product_image(
    product_id: str,
    image: UploadFile = File(...),
    admin: dict = Depends(require_admin),
):
    db = get_db()
    doc = await db["products"].find_one({"_id": product_id})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid image type. Allowed: {', '.join(ALLOWED_IMAGE_TYPES)}",
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await image.read()
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Image too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)

    ext = image.filename.rsplit(".", 1)[-1] if "." in image.filename else "jpg"
    filename = f"{product_id}_{uuid.uuid4().hex[:8]}.{ext}"
    file_path = os.path.join(upload_dir, filename)

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    image_url = f"/uploads/{filename}"
    await db["products"].update_one(
        {"_id": product_id},
        {"$set": {"imageUrl": image_url, "updatedAt": datetime.now(timezone.utc)}},
    )

    return {"success": True, "imageUrl": image_url}
