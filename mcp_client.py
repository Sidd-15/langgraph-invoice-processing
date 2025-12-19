class MCPClient:
    def call_common(self, ability, params):
        print(f"[MCP:COMMON] Calling {ability} with {params}")
        return {"success": True, "data": {}}
    
    def call_atlas(self, ability, params):
        print(f"[MCP:ATLAS] Calling {ability} with {params}")
        return {"success": True, "data": {}}