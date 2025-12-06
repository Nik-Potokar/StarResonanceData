# Quick Start Guide

## Get Started in 30 Seconds

```bash
# 1. Navigate to the API directory
cd api

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
python main.py
```

## Access the API

- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **API Base URL**: http://localhost:8000

## Try Some Example Requests

### Get API Health & Stats
```bash
curl http://localhost:8000/health
```

### Search for Items
```bash
curl "http://localhost:8000/api/items/search/blade?limit=5"
```

### Get Item Details
```bash
curl http://localhost:8000/api/items/1
```

### Browse Shop Items with Prices
```bash
curl "http://localhost:8000/api/shops/items?limit=10"
```

### Filter by Quality (Legendary Items)
```bash
curl "http://localhost:8000/api/items?quality=5&page_size=20"
```

### Get All Categories
```bash
curl http://localhost:8000/api/categories
```

## What's Loaded?

The API automatically loads:
- **6,375 items** from ItemTable.json
- **83 item categories** from ItemTypeTable.json
- **89 shops/malls** from MallTable.json
- **1,216 shop items** with pricing from MallItemTable.json
- **30 exchange shops** from ExchangeTable.json

## Next Steps

1. Visit http://localhost:8000/docs for full interactive documentation
2. Test endpoints using the Swagger UI
3. Build your application using the API
4. See README.md for detailed documentation
