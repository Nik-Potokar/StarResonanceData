import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from models import Item, ItemType, MallItem, Mall, ExchangeItem, Exchange


class DataLoader:
    """Loads and manages game data from JSON files"""

    def __init__(self, data_dir: str = "../ztable"):
        self.data_dir = Path(data_dir)
        self.items: Dict[int, Item] = {}
        self.item_types: Dict[int, ItemType] = {}
        self.mall_items: Dict[int, MallItem] = {}
        self.malls: Dict[int, Mall] = {}
        self.exchange_items: Dict[int, ExchangeItem] = {}
        self.exchanges: Dict[int, Exchange] = {}

        # Load all data
        self._load_items()
        self._load_item_types()
        self._load_mall_data()
        self._load_exchange_data()

    def _load_json_file(self, filename: str) -> Optional[Dict]:
        """Load a JSON file from the data directory"""
        file_path = self.data_dir / filename
        if not file_path.exists():
            print(f"Warning: {filename} not found at {file_path}")
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            return None

    def _load_items(self):
        """Load ItemTable.json"""
        data = self._load_json_file("ItemTable.json")
        if not data:
            return

        for item_id, item_data in data.items():
            try:
                self.items[int(item_id)] = Item(**item_data)
            except Exception as e:
                print(f"Error parsing item {item_id}: {e}")

    def _load_item_types(self):
        """Load ItemTypeTable.json"""
        data = self._load_json_file("ItemTypeTable.json")
        if not data:
            return

        for type_id, type_data in data.items():
            try:
                self.item_types[int(type_id)] = ItemType(**type_data)
            except Exception as e:
                print(f"Error parsing item type {type_id}: {e}")

    def _load_mall_data(self):
        """Load MallTable.json and MallItemTable.json"""
        # Load malls
        mall_data = self._load_json_file("MallTable.json")
        if mall_data:
            for mall_id, data in mall_data.items():
                try:
                    self.malls[int(mall_id)] = Mall(**data)
                except Exception as e:
                    print(f"Error parsing mall {mall_id}: {e}")

        # Load mall items
        mall_item_data = self._load_json_file("MallItemTable.json")
        if mall_item_data:
            for item_id, data in mall_item_data.items():
                try:
                    self.mall_items[int(item_id)] = MallItem(**data)
                except Exception as e:
                    print(f"Error parsing mall item {item_id}: {e}")

    def _load_exchange_data(self):
        """Load ExchangeTable.json and ExchangeItemTable.json"""
        # Load exchanges
        exchange_data = self._load_json_file("ExchangeTable.json")
        if exchange_data:
            for exchange_id, data in exchange_data.items():
                try:
                    self.exchanges[int(exchange_id)] = Exchange(**data)
                except Exception as e:
                    print(f"Error parsing exchange {exchange_id}: {e}")

        # Load exchange items
        exchange_item_data = self._load_json_file("ExchangeItemTable.json")
        if exchange_item_data:
            for item_id, data in exchange_item_data.items():
                try:
                    self.exchange_items[int(item_id)] = ExchangeItem(**data)
                except Exception as e:
                    print(f"Error parsing exchange item {item_id}: {e}")

    # Query methods
    def get_item(self, item_id: int) -> Optional[Item]:
        """Get item by ID"""
        return self.items.get(item_id)

    def get_items(self,
                  type_filter: Optional[int] = None,
                  quality_filter: Optional[int] = None,
                  search: Optional[str] = None,
                  limit: int = 100,
                  offset: int = 0) -> List[Item]:
        """Get items with optional filtering"""
        items = list(self.items.values())

        # Apply filters
        if type_filter is not None:
            items = [i for i in items if i.type == type_filter]

        if quality_filter is not None:
            items = [i for i in items if i.quality == quality_filter]

        if search:
            search_lower = search.lower()
            items = [i for i in items if search_lower in i.name.lower()]

        # Apply pagination
        total = len(items)
        items = items[offset:offset + limit]

        return items, total

    def get_item_type(self, type_id: int) -> Optional[ItemType]:
        """Get item type by ID"""
        return self.item_types.get(type_id)

    def get_all_item_types(self) -> List[ItemType]:
        """Get all item types"""
        return list(self.item_types.values())

    def get_mall(self, mall_id: int) -> Optional[Mall]:
        """Get mall by ID"""
        return self.malls.get(mall_id)

    def get_all_malls(self) -> List[Mall]:
        """Get all malls"""
        return list(self.malls.values())

    def get_mall_items(self, mall_id: Optional[int] = None) -> List[MallItem]:
        """Get mall items, optionally filtered by mall"""
        items = list(self.mall_items.values())
        # Note: The MallItemTable doesn't seem to have a direct mall_id reference
        # You might need to use other fields or cross-reference with other tables
        return items

    def get_mall_item_with_details(self, mall_item_id: int) -> Optional[tuple]:
        """Get mall item with full item details"""
        mall_item = self.mall_items.get(mall_item_id)
        if not mall_item:
            return None

        item_details = self.get_item(mall_item.item_id)
        return mall_item, item_details

    def get_exchange(self, exchange_id: int) -> Optional[Exchange]:
        """Get exchange by ID"""
        return self.exchanges.get(exchange_id)

    def get_all_exchanges(self) -> List[Exchange]:
        """Get all exchanges"""
        return list(self.exchanges.values())

    def get_exchange_items(self, exchange_id: Optional[int] = None) -> List[ExchangeItem]:
        """Get exchange items"""
        return list(self.exchange_items.values())

    def get_exchange_item_with_details(self, exchange_item_id: int) -> Optional[tuple]:
        """Get exchange item with full item details"""
        exchange_item = self.exchange_items.get(exchange_item_id)
        if not exchange_item:
            return None

        item_details = self.get_item(exchange_item.item_id)
        return exchange_item, item_details

    def search_items(self, query: str, limit: int = 50) -> List[Item]:
        """Search items by name"""
        query_lower = query.lower()
        results = [
            item for item in self.items.values()
            if query_lower in item.name.lower()
        ]
        return results[:limit]

    def get_stats(self) -> Dict:
        """Get data statistics"""
        return {
            "items": len(self.items),
            "item_types": len(self.item_types),
            "malls": len(self.malls),
            "mall_items": len(self.mall_items),
            "exchanges": len(self.exchanges),
            "exchange_items": len(self.exchange_items),
        }


# Global data loader instance
_data_loader: Optional[DataLoader] = None


def get_data_loader() -> DataLoader:
    """Get or create the global data loader instance"""
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader()
    return _data_loader
