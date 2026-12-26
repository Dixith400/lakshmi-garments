import re
import traceback
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routers import auth, products, orders, payments, settings, categories, images, addresses, cart, wishlist
from app.config import ALLOWED_ORIGINS

app = FastAPI(title="Lakshmi Garments & Jewelry API")

# Vercel preview deployments get different URLs, so allow any *.vercel.app too
VERCEL_REGEX = r"https://[a-zA-Z0-9-]+\.vercel\.app"

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=VERCEL_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Unhandled exceptions become 500s OUTSIDE the CORS middleware, so they carry no
# CORS headers and the browser shows a misleading "CORS" error.
# This handler prints the REAL traceback (visible in Render logs) and adds the
# headers back so the browser shows the actual 500.
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    traceback.print_exception(type(exc), exc, exc.__traceback__)
    origin = request.headers.get("origin", "")
    headers = {}
    if origin in ALLOWED_ORIGINS or re.fullmatch(VERCEL_REGEX, origin):
        headers = {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
        }
    return JSONResponse({"detail": "Internal server error"}, status_code=500, headers=headers)


app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(settings.router)
app.include_router(categories.router)
app.include_router(images.router)
app.include_router(addresses.router)
app.include_router(cart.router)
app.include_router(wishlist.router)


@app.get("/api/health")
def health():
    return {"ok": True}