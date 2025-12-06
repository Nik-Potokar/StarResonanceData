# Star Resonance Market Data API

A RESTful API for accessing Blue Protocol: Star Resonance game data, including items, shops, market listings, and prices.

## Features

- 🎮 **Complete Item Database** - Access all game items with detailed information
- 🏪 **Shop & Mall Data** - Browse shop inventories with pricing information
- 💰 **Market Listings** - Exchange items and pricing data
- 🔍 **Search & Filtering** - Find items by name, type, quality, and more
- 📊 **Interactive Documentation** - Auto-generated OpenAPI/Swagger docs
- ⚡ **Fast & Lightweight** - In-memory data loading for quick responses

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. Navigate to the API directory:
```bash
cd api
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the API server:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. Access the API:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000

## API Endpoints

### General

- `GET /` - API information and available endpoints
- `GET /health` - Health check with statistics
- `GET /api/stats` - Database statistics

### Items

- `GET /api/items` - Get paginated list of items with filtering
  - Query params: `page`, `page_size`, `type`, `quality`, `search`
- `GET /api/items/{item_id}` - Get specific item details
- `GET /api/items/search/{query}` - Search items by name

### Categories

- `GET /api/categories` - Get all item categories/types
- `GET /api/categories/{category_id}` - Get specific category
- `GET /api/categories/{category_id}/items` - Get items in category

### Shops

- `GET /api/shops` - Get all shops/malls
- `GET /api/shops/{shop_id}` - Get specific shop details
- `GET /api/shops/items` - Get all shop items with pricing
- `GET /api/shops/items/{item_id}` - Get specific shop item with pricing

### Market/Exchange

- `GET /api/market/exchanges` - Get all exchange shops
- `GET /api/market/exchanges/{exchange_id}` - Get specific exchange
- `GET /api/market/listings` - Get all market/exchange listings
- `GET /api/market/listings/{item_id}` - Get specific market listing

## Example Requests

### Get all items (paginated)
```bash
curl "http://localhost:8000/api/items?page=1&page_size=20"
```

### Search for items by name
```bash
curl "http://localhost:8000/api/items/search/sword"
```

### Filter items by quality (Legendary items)
```bash
curl "http://localhost:8000/api/items?quality=5&page_size=50"
```

### Get specific item details
```bash
curl "http://localhost:8000/api/items/1"
```

### Get all shop items with prices
```bash
curl "http://localhost:8000/api/shops/items?limit=100"
```

### Get market listings
```bash
curl "http://localhost:8000/api/market/listings?limit=50"
```

## Response Examples

### Item Response
```json
{
  "item": {
    "id": 1,
    "name": "Judgment Blade- Scythe Long Blade",
    "icon": "ui/atlas/weap_icon/weap_equip_square_03",
    "type": 801,
    "quality": 4,
    "description": "Close-range weapon...",
    "overlap": 9999,
    "time_type": 0
  },
  "type_info": {
    "id": 801,
    "name": "Weapon",
    "package": 1,
    "classify": 1,
    "sort_id": 100
  }
}
```

### Paginated Items Response
```json
{
  "items": [...],
  "total": 1523,
  "page": 1,
  "page_size": 50,
  "total_pages": 31
}
```

### Shop Item with Pricing
```json
{
  "mall_item": {
    "id": 10002,
    "item_id": 10002,
    "quantity": 100,
    "item_name": "Rose Orb Store - Luno",
    "cost": {
      "10003": 1
    },
    "sort": 999999
  },
  "item_details": {
    "id": 10002,
    "name": "Luno",
    "icon": "ui/atlas/currency_icon/icon_money_01",
    "type": 101,
    "quality": 3
  }
}
```

## Data Models

### Item Quality Levels
- `1` - Common
- `2` - Uncommon
- `3` - Rare
- `4` - Epic
- `5` - Legendary

### Item Types
Item types are defined in the `ItemTypeTable.json` and include:
- Weapons (type: 801-899)
- Armor (type: 901-999)
- Consumables (type: 301-399)
- Currency (type: 101-199)
- Quest Items
- And more...

## Configuration

### Data Directory
By default, the API looks for data files in `../ztable`. To change this, modify the `data_dir` parameter in `data_loader.py`:

```python
data = DataLoader(data_dir="/path/to/your/ztable")
```

### Port Configuration
To run on a different port:

```bash
uvicorn main:app --port 8080
```

## Development

### Project Structure
```
api/
├── main.py              # FastAPI application and endpoints
├── models.py            # Pydantic data models
├── data_loader.py       # JSON data loading and querying
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

### Adding New Endpoints

1. Define response models in `models.py`
2. Add data loading methods in `data_loader.py`
3. Create endpoints in `main.py`

## Performance

- Data is loaded into memory on startup for fast access
- Average response time: <10ms for most queries
- Supports filtering, pagination, and search
- No database required - uses JSON files directly

## CORS

CORS is enabled by default to allow requests from any origin. To restrict this in production, modify the CORS middleware in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    ...
)
```

## Production Deployment

### Using Uvicorn
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Gunicorn
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker (Optional)
A Dockerfile is provided for containerized deployment:

```bash
docker build -t star-resonance-api .
docker run -p 8000:8000 star-resonance-api
```

## Data Source

This API uses game data from Blue Protocol: Star Resonance (version 1.0.28727.124), including:
- Item definitions
- Shop and mall configurations
- Exchange/market data
- Item categorization

## License

This is a data extraction tool for educational purposes. All game data belongs to the original creators of Blue Protocol: Star Resonance.

## Support

For issues or questions, please refer to the interactive documentation at `/docs` or contact the repository maintainer.

## Version History

- **1.0.0** - Initial release
  - Complete item database API
  - Shop and mall endpoints
  - Market/exchange listings
  - Search and filtering
  - Auto-generated documentation
