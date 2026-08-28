from langchain_core.tools import tool
from dataclasses import dataclass, field

@dataclass
class InventoryItem:
    vin: str
    make: str
    model: str
    trim: str
    year: int
    price: float
    features: list[str] = field(default_factory=list)
    available: bool = True

class InventoryStore:
    """Swap this for a real vector-search-backed catalog (e.g. embeddings over
    a dealership DMS feed) — the tool interface below stays identical."""
    def __init__(self, items: list[InventoryItem]):
        self.items = items

    def search(self, query: str, limit: int = 5) -> list[InventoryItem]:
        q = query.lower()
        scored = []
        for item in self.items:
            haystack = f"{item.year} {item.make} {item.model} {item.trim} {' '.join(item.features)}".lower()
            score = sum(1 for word in q.split() if word in haystack)
            if score:
                scored.append((score, item))
        scored.sort(key=lambda t: -t[0])
        return [item for _, item in scored[:limit]]


_store = InventoryStore(items=[
    InventoryItem("VIN001", "Toyota", "RAV4", "XLE", 2024, 31995, ["AWD", "Apple CarPlay", "Lane Assist"]),
    InventoryItem("VIN002", "Toyota", "Camry", "SE", 2024, 27995, ["Hybrid", "Backup Camera"]),
    InventoryItem("VIN003", "Ford", "F-150", "XLT", 2023, 42995, ["4x4", "Tow Package", "Crew Cab"]),
])

@tool
def search_inventory(query: str) -> str:
    """Search the dealership's current vehicle inventory. Use this for any question
    about specific vehicles, trims, prices, or availability. Never state a price or
    VIN without calling this tool first."""
    results = _store.search(query)
    if not results:
        return "No matching vehicles currently in stock."
    return "\n".join(
        f"- {i.year} {i.make} {i.model} {i.trim} | ${i.price:,.0f} | "
        f"{'In stock' if i.available else 'Sold'} | Features: {', '.join(i.features)}"
        for i in results
    )