# Listing 8.10  Mock farm-input services as an MCP server  (ch08/listing_08_10.py)
import asyncio
import json

from mcp import Client
from mcp.server.mcpserver import MCPServer

# Invented data for teaching: kwacha per 50 kg bag (seed: per 25 kg bag)
PRICES = {"compound_d": 950, "urea": 1100, "maize_seed": 1450}
STOCK = {"Chongwe": {"compound_d": 40, "urea": 6, "maize_seed": 12},
         "Mumbwa": {"compound_d": 3, "urea": 30, "maize_seed": 20}}
RAIN_MM = {"Chongwe": [0, 0, 4, 12, 25, 30, 18], "Mumbwa": [0, 0, 0, 0, 2, 6, 10]}
ORDERS = []  # what place_order has written; tests read it

server = MCPServer("kulima-inputs")


@server.tool()
def check_stock(depot: str) -> str:
    """Bags of each input in stock at a depot (Chongwe or Mumbwa)."""
    return json.dumps(STOCK.get(depot.title(), {"error": f"unknown depot {depot}"}))


@server.tool()
def get_prices() -> str:
    """Price in kwacha per bag for each input."""
    return json.dumps(PRICES)


@server.tool()
def rain_forecast(district: str) -> str:
    """Forecast rainfall in mm for each of the next 7 days."""
    return json.dumps({"mm_per_day": RAIN_MM.get(district.title())})


@server.tool()
def place_order(depot: str, items: dict[str, int], budget_zmw: float) -> str:
    """Order bags from a depot. Refuses orders over budget or over stock."""
    depot, stock = depot.title(), STOCK.get(depot.title(), {})
    cost = sum(PRICES[i] * n for i, n in items.items() if i in PRICES)
    short = {i: n for i, n in items.items() if n > stock.get(i, 0)}
    if cost > budget_zmw or short or not set(items) <= set(PRICES):
        return json.dumps({"error": "refused", "cost": cost, "short": short})
    ORDERS.append({"depot": depot, "items": items, "cost": cost})
    return json.dumps({"ordered": items, "cost": cost})


async def demo():
    async with Client(server) as client:
        names = [t.name for t in (await client.list_tools()).tools]
        print("tools:", names)
        for name, args in [("check_stock", {"depot": "chongwe"}),
                           ("place_order", {"depot": "Chongwe", "budget_zmw": 5000,
                                            "items": {"urea": 8}})]:
            result = await client.call_tool(name, args)
            print(f"{name}: {result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(demo())
