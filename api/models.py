from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from enum import Enum


class ItemQuality(int, Enum):
    """Item quality/rarity levels"""
    COMMON = 1
    UNCOMMON = 2
    RARE = 3
    EPIC = 4
    LEGENDARY = 5


class Item(BaseModel):
    """Item model based on ItemTable.json"""
    id: int = Field(..., alias="Id")
    name: str = Field(..., alias="Name")
    icon: Optional[str] = Field(None, alias="Icon")
    type: int = Field(..., alias="Type")
    quality: int = Field(..., alias="Quality")
    description: Optional[str] = Field(None, alias="Description")
    overlap: Optional[int] = Field(None, alias="Overlap")  # Stack size
    time_type: Optional[int] = Field(None, alias="TimeType")

    class Config:
        populate_by_name = True


class ItemType(BaseModel):
    """Item category/type model"""
    id: int = Field(..., alias="Id")
    name: Any = Field(..., alias="Name")  # Can be string or mlstring object
    package: Optional[int] = Field(None, alias="Package")
    classify: Optional[int] = Field(None, alias="Classify")
    sort_id: Optional[int] = Field(None, alias="SortId")

    class Config:
        populate_by_name = True


class MallItem(BaseModel):
    """Mall/Shop item with pricing"""
    id: int = Field(..., alias="Id")
    item_id: int = Field(..., alias="ItemId")
    quantity: int = Field(..., alias="Quantity")
    item_name: Optional[str] = Field(None, alias="ItemName")
    cost: Dict[str, int] = Field(default_factory=dict, alias="Cost")  # Currency ID -> Amount
    sort: Optional[int] = Field(None, alias="Sort")
    original_price: Optional[Dict[str, int]] = Field(None, alias="OriginalPrice")

    class Config:
        populate_by_name = True


class Mall(BaseModel):
    """Mall/Shop configuration"""
    id: int = Field(..., alias="Id")
    name: Any = Field(..., alias="Name")
    type: Optional[int] = Field(None, alias="Type")
    sort: Optional[int] = Field(None, alias="Sort")

    class Config:
        populate_by_name = True


class ExchangeItem(BaseModel):
    """Exchange item with costs"""
    id: int = Field(..., alias="Id")
    item_id: int = Field(..., alias="ItemId")
    item_num: Optional[int] = Field(None, alias="ItemNum")
    cost: Optional[Dict[str, int]] = Field(None, alias="Cost")
    sort: Optional[int] = Field(None, alias="Sort")

    class Config:
        populate_by_name = True


class Exchange(BaseModel):
    """Exchange shop configuration"""
    id: int = Field(..., alias="Id")
    shop_name: str = Field(..., alias="ShopName")
    system_id: Optional[int] = Field(None, alias="SystemId")

    class Config:
        populate_by_name = True


# Response models
class ItemResponse(BaseModel):
    """Single item response"""
    item: Item
    type_info: Optional[ItemType] = None


class ItemListResponse(BaseModel):
    """Paginated item list response"""
    items: List[Item]
    total: int
    page: int
    page_size: int
    total_pages: int


class ShopItemResponse(BaseModel):
    """Shop item with full details"""
    mall_item: MallItem
    item_details: Optional[Item] = None


class ShopResponse(BaseModel):
    """Shop with items"""
    shop: Mall
    items: List[ShopItemResponse]


class MarketListingResponse(BaseModel):
    """Market/Exchange listing"""
    exchange_item: ExchangeItem
    item_details: Optional[Item] = None


class HealthResponse(BaseModel):
    """API health check response"""
    status: str
    version: str
    items_loaded: int
    shops_loaded: int
    exchanges_loaded: int
