
import time
import httpx
import razorpay
from supabase import create_client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, \
    RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET

# Service-role client: bypasses RLS. Only the backend may use it.
supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

# Razorpay client (test mode keys)
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))


def with_retry(fn, attempts=3, delay=0.4):
    """Run fn(); if the network connection to Supabase was dropped, try again.

    httpx.TransportError covers RemoteProtocolError, ReadError, ConnectError
    and timeouts, which are the errors a stale/overloaded connection throws.
    """
    for i in range(attempts):
        try:
            return fn()
        except httpx.TransportError as e:
            print(f"[db] transport error (attempt {i + 1}/{attempts}): {e!r}")
            if i == attempts - 1:
                raise                      # out of retries -> let it surface
            time.sleep(delay * (i + 1))    # wait 0.4s, then 0.8s