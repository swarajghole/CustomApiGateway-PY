import httpx
from typing import Dict, Any, Optional
import asyncio
from app.models.routes import ServiceConfig

class HTTPClient:
    def __init__(self):
        self.clients: Dict[str, httpx.AsyncClient] = {}
        self.current_index: Dict[str, int] = {}
        
    async def get_client(self, service_name: str) -> httpx.AsyncClient:
        if service_name not in self.clients:
            self.clients[service_name] = httpx.AsyncClient(timeout=30)
        return self.clients[service_name]
    
    def get_next_url(self, service_config: ServiceConfig) -> str:
        """Get next URL based on load balancing strategy"""
        if service_config.name not in self.current_index:
            self.current_index[service_config.name] = 0
            
        urls = service_config.base_urls
        current_idx = self.current_index[service_config.name]
        
        if service_config.load_balancing == "round_robin":
            url = urls[current_idx]
            self.current_index[service_config.name] = (current_idx + 1) % len(urls)
        elif service_config.load_balancing == "random":
            import random
            url = random.choice(urls)
        else:  # least_connections or default to first
            url = urls[0]
            
        return url
    
    async def forward_request(
        self, 
        service_config: ServiceConfig,
        method: str,
        path: str,
        headers: Dict[str, str],
        body: Optional[Any] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> httpx.Response:
        """Forward request to appropriate service"""
        client = await self.get_client(service_config.name)
        base_url = self.get_next_url(service_config)
        url = f"{base_url}{path}"
        
        # Prepare request parameters
        request_params = {
            "method": method,
            "url": url,
            "headers": {k: v for k, v in headers.items() 
                       if k.lower() not in ['host', 'content-length']},
            "params": params,
            "timeout": service_config.timeout
        }
        
        if body and method in ["POST", "PUT", "PATCH"]:
            request_params["json"] = body
            
        # Execute request with retries
        for attempt in range(service_config.max_retries):
            try:
                response = await client.request(**request_params)
                return response
            except (httpx.ConnectError, httpx.TimeoutException) as e:
                if attempt == service_config.max_retries - 1:
                    raise e
                await asyncio.sleep(1 * (attempt + 1))
                
        raise httpx.RequestError("Max retries exceeded")
    
    async def close(self):
        """Close all HTTP clients"""
        for client in self.clients.values():
            await client.aclose()

http_client = HTTPClient()