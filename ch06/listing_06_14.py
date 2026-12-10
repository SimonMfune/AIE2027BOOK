# Listing 6.14  A minimal MCP server with one tool  (ch06/listing_06_14.py)
import asyncio
import json

from mcp import Client
from mcp.server.mcpserver import MCPServer

from listing_06_13 import PriceQuery, get_price

server = MCPServer("kulima-prices")


@server.tool()
def market_price(crop: str, district: str) -> str:
    """Latest Kulima Trust market-day price, in kwacha per 50 kg bag."""
    args = PriceQuery(crop=crop, district=district)  # same validation as before
    return json.dumps(get_price(args))


async def main():
    async with Client(server) as client:  # an in-process client, for testing
        tools = await client.list_tools()
        for tool in tools.tools:
            print(f"tool: {tool.name}: {tool.description}")
            print(f"   inputs: {list(tool.input_schema['properties'])}")
        result = await client.call_tool("market_price",
                                        {"crop": "soybean", "district": "Chongwe"})
        print("result:", result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())  # to serve real clients over stdio instead: server.run()
