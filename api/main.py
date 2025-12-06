from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import math

from models import (
    Item, ItemType, ItemListResponse, ItemResponse,
    ShopItemResponse, ShopResponse, MarketListingResponse,
    HealthResponse
)
from data_loader import get_data_loader

# Initialize FastAPI app
app = FastAPI(
    title="Star Resonance Market Data API",
    description="API for Blue Protocol: Star Resonance game market, shop, and item data",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize data loader
data = get_data_loader()


@app.on_event("startup")
async def startup_event():
    """Load data on startup"""
    stats = data.get_stats()
    print("=" * 50)
    print("Star Resonance Market Data API Started")
    print("=" * 50)
    print(f"Loaded {stats['items']:,} items")
    print(f"Loaded {stats['item_types']:,} item types")
    print(f"Loaded {stats['malls']:,} malls")
    print(f"Loaded {stats['mall_items']:,} mall items")
    print(f"Loaded {stats['exchanges']:,} exchanges")
    print(f"Loaded {stats['exchange_items']:,} exchange items")
    print("=" * 50)
    print("API Documentation: http://localhost:8000/docs")
    print("=" * 50)


@app.get("/", tags=["General"])
async def root():
    """API root endpoint"""
    return {
        "name": "Star Resonance Market Data API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "items": "/api/items",
            "categories": "/api/categories",
            "shops": "/api/shops",
            "market": "/api/market"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    stats = data.get_stats()
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        items_loaded=stats["items"],
        shops_loaded=stats["malls"],
        exchanges_loaded=stats["exchanges"]
    )


# ============================================================================
# ITEM ENDPOINTS
# ============================================================================

@app.get("/api/items", response_model=ItemListResponse, tags=["Items"])
async def get_items(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=500, description="Items per page"),
    type: Optional[int] = Query(None, description="Filter by item type ID"),
    quality: Optional[int] = Query(None, ge=1, le=5, description="Filter by quality (1-5)"),
    search: Optional[str] = Query(None, description="Search by item name")
):
    """
    Get paginated list of items with optional filtering

    - **page**: Page number (starting from 1)
    - **page_size**: Number of items per page (max 500)
    - **type**: Filter by item type ID
    - **quality**: Filter by quality/rarity (1=Common, 5=Legendary)
    - **search**: Search by item name (case-insensitive)
    """
    offset = (page - 1) * page_size
    items, total = data.get_items(
        type_filter=type,
        quality_filter=quality,
        search=search,
        limit=page_size,
        offset=offset
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return ItemListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@app.get("/api/items/{item_id}", response_model=ItemResponse, tags=["Items"])
async def get_item(item_id: int):
    """
    Get detailed information about a specific item

    - **item_id**: The item's unique ID
    """
    item = data.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")

    # Get type info if available
    type_info = data.get_item_type(item.type)

    return ItemResponse(
        item=item,
        type_info=type_info
    )


@app.get("/api/items/search/{query}", response_model=List[Item], tags=["Items"])
async def search_items(
    query: str,
    limit: int = Query(50, ge=1, le=200, description="Maximum results")
):
    """
    Search for items by name

    - **query**: Search term (case-insensitive)
    - **limit**: Maximum number of results
    """
    results = data.search_items(query, limit=limit)
    return results


# ============================================================================
# CATEGORY ENDPOINTS
# ============================================================================

@app.get("/api/categories", response_model=List[ItemType], tags=["Categories"])
async def get_categories():
    """
    Get all item categories/types

    Returns a list of all item categories with their IDs and names
    """
    return data.get_all_item_types()


@app.get("/api/categories/{category_id}", response_model=ItemType, tags=["Categories"])
async def get_category(category_id: int):
    """
    Get specific category details

    - **category_id**: The category's unique ID
    """
    category = data.get_item_type(category_id)
    if not category:
        raise HTTPException(status_code=404, detail=f"Category {category_id} not found")
    return category


@app.get("/api/categories/{category_id}/items", response_model=List[Item], tags=["Categories"])
async def get_items_by_category(
    category_id: int,
    limit: int = Query(100, ge=1, le=500, description="Maximum results")
):
    """
    Get all items in a specific category

    - **category_id**: The category's unique ID
    - **limit**: Maximum number of results
    """
    items, _ = data.get_items(type_filter=category_id, limit=limit)
    return items


# ============================================================================
# SHOP ENDPOINTS
# ============================================================================

@app.get("/api/shops", tags=["Shops"])
async def get_shops():
    """
    Get all available shops/malls

    Returns a list of all shops in the game
    """
    shops = data.get_all_malls()
    return {
        "shops": shops,
        "total": len(shops)
    }


@app.get("/api/shops/items", tags=["Shops"])
async def get_all_shop_items(
    limit: int = Query(100, ge=1, le=500, description="Maximum results")
):
    """
    Get all items available in shops with pricing

    - **limit**: Maximum number of results
    """
    mall_items = data.get_mall_items()[:limit]

    results = []
    for mall_item in mall_items:
        item_details = data.get_item(mall_item.item_id)
        results.append({
            "mall_item": mall_item,
            "item_details": item_details
        })

    return {
        "items": results,
        "total": len(results)
    }


@app.get("/api/shops/items/{item_id}", tags=["Shops"])
async def get_shop_item(item_id: int):
    """
    Get detailed information about a shop item including pricing

    - **item_id**: The shop item's unique ID
    """
    result = data.get_mall_item_with_details(item_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Shop item {item_id} not found")

    mall_item, item_details = result
    return {
        "mall_item": mall_item,
        "item_details": item_details
    }


@app.get("/api/shops/{shop_id}", tags=["Shops"])
async def get_shop(shop_id: int):
    """
    Get detailed information about a specific shop

    - **shop_id**: The shop's unique ID
    """
    shop = data.get_mall(shop_id)
    if not shop:
        raise HTTPException(status_code=404, detail=f"Shop {shop_id} not found")
    return shop


# ============================================================================
# MARKET/EXCHANGE ENDPOINTS
# ============================================================================

@app.get("/api/market/exchanges", tags=["Market"])
async def get_exchanges():
    """
    Get all exchange shops

    Returns a list of all exchange shops (NPC exchanges)
    """
    exchanges = data.get_all_exchanges()
    return {
        "exchanges": exchanges,
        "total": len(exchanges)
    }


@app.get("/api/market/exchanges/{exchange_id}", tags=["Market"])
async def get_exchange(exchange_id: int):
    """
    Get detailed information about a specific exchange

    - **exchange_id**: The exchange's unique ID
    """
    exchange = data.get_exchange(exchange_id)
    if not exchange:
        raise HTTPException(status_code=404, detail=f"Exchange {exchange_id} not found")
    return exchange


@app.get("/api/market/listings", tags=["Market"])
async def get_market_listings(
    limit: int = Query(100, ge=1, le=500, description="Maximum results")
):
    """
    Get market/exchange item listings

    Returns items available for exchange with their costs

    - **limit**: Maximum number of results
    """
    exchange_items = data.get_exchange_items()[:limit]

    results = []
    for exchange_item in exchange_items:
        item_details = data.get_item(exchange_item.item_id)
        results.append({
            "exchange_item": exchange_item,
            "item_details": item_details
        })

    return {
        "listings": results,
        "total": len(results)
    }


@app.get("/api/market/listings/{item_id}", tags=["Market"])
async def get_market_listing(item_id: int):
    """
    Get detailed information about a market listing

    - **item_id**: The exchange item's unique ID
    """
    result = data.get_exchange_item_with_details(item_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Market listing {item_id} not found")

    exchange_item, item_details = result
    return {
        "exchange_item": exchange_item,
        "item_details": item_details
    }


# ============================================================================
# STATISTICS
# ============================================================================

@app.get("/api/stats", tags=["General"])
async def get_stats():
    """
    Get database statistics

    Returns counts of all data loaded in the API
    """
    return data.get_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
