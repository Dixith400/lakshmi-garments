// Helpers that make the frontend gentle on a free-tier Render server:
//  - fetchImagesBatch: ONE request for many products' images (instead of one each)
//  - apiRetry: retries GET requests that fail because the server is waking up
import { api } from './api.js';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Retry a GET a few times with a growing pause. NEVER use this for POST/PATCH/DELETE,
// retrying those could create duplicates.
export async function apiRetry(path, tries = 3) {
  for (let i = 0; i < tries; i++) {
    try {
      return await api(path);
    } catch (err) {
      if (i === tries - 1) throw err;       // out of attempts -> let the caller handle it
      await sleep(600 * (i + 1));           // wait 0.6s, then 1.2s
    }
  }
}

// Returns { [productId]: [ {image_url, ...}, ... ] } for all given products.
// Products with no gallery images get [] so callers know "fetched, nothing there".
export async function fetchImagesBatch(productIds) {
  const unique = [...new Set(productIds.filter(Boolean))];
  const result = {};

  // chunks of 50 ids keep the URL short (backend caps at 100)
  for (let i = 0; i < unique.length; i += 50) {
    const chunk = unique.slice(i, i + 50);
    const data = await apiRetry(`/product-images?ids=${chunk.join(',')}`);
    Object.assign(result, data);
  }

  unique.forEach((id) => { if (!result[id]) result[id] = []; });
  return result;
}