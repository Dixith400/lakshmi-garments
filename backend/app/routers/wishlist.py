from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.db import supabase, with_retry
from app.deps import get_current_user

router = APIRouter()


class WishlistIn(BaseModel):
    product_id: str


@router.get("/api/wishlist")
def get_wishlist(user: dict = Depends(get_current_user)):
    rows = with_retry(lambda: supabase.table("wishlist_items").select("*")
                      .eq("user_id", user.id).order("created_at", desc=True).execute().data)
    ids = list({r["product_id"] for r in rows if r["product_id"]})
    if not ids:
        return []
    # ONE query for all wishlisted products, then look them up from a dict
    prods = with_retry(lambda: supabase.table("products").select("*").in_("id", ids).execute().data)
    by_id = {p["id"]: p for p in prods}
    return [{**r, "product": by_id[r["product_id"]]} for r in rows if r["product_id"] in by_id]


@router.post("/api/wishlist")
def add_to_wishlist(item: WishlistIn, user: dict = Depends(get_current_user)):
    existing = supabase.table("wishlist_items").select("id") \
        .eq("user_id", user.id).eq("product_id", item.product_id).execute().data
    if existing:
        return existing[0]  # already wishlisted, no-op
    created = supabase.table("wishlist_items").insert({
        "user_id": user.id, "product_id": item.product_id
    }).execute().data[0]
    return created


@router.delete("/api/wishlist/{product_id}")
def remove_from_wishlist(product_id: str, user: dict = Depends(get_current_user)):
    supabase.table("wishlist_items").delete() \
        .eq("user_id", user.id).eq("product_id", product_id).execute()
    return {"deleted": True}