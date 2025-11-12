from fastapi import Request, HTTPException
from typing import Dict, List, Optional
from app.models.routes import RouteConfig, GatewayConfig, ServiceConfig
from app.utils.http_client import http_client
import re

class Router:
    def __init__(self, config: GatewayConfig):
        self.config = config
        self.routes = config.routes
        self.services = config.services
        
    def find_route(self, path: str, method: str) -> Optional[RouteConfig]:
        """Find matching route for the request"""
        for route in self.routes:
            if method not in route.methods:
                continue
                
            if route.path_match == "exact":
                if path == route.path:
                    return route
            else:  # prefix matching
                if path.startswith(route.path):
                    return route
                    
        return None
    
    def get_service_config(self, service_name: str) -> ServiceConfig:
        """Get service configuration by name"""
        if service_name not in self.services:
            raise HTTPException(404, f"Service '{service_name}' not found")
        return self.services[service_name]
    
    def build_target_path(self, route: RouteConfig, original_path: str) -> str:
        """Build target path by optionally stripping the route path"""
        if route.strip_path:
            # Remove the route path from the original path
            target_path = original_path[len(route.path):]
            if not target_path.startswith('/'):
                target_path = '/' + target_path
            return target_path
        return original_path
    
    async def route_request(self, request: Request) -> Dict:
        """Route the incoming request to the appropriate service"""
        # Find matching route
        route = self.find_route(request.url.path, request.method)
        if not route:
            raise HTTPException(404, "Route not found")
        
        # Get service configuration
        service_config = self.get_service_config(route.service)
        
        # Build target path
        target_path = self.build_target_path(route, request.url.path)
        
        # Prepare request data
        headers = dict(request.headers)
        params = dict(request.query_params)
        
        # Get request body for appropriate methods
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.json()
            except:
                body = await request.body()
        
        # Forward request
        response = await http_client.forward_request(
            service_config=service_config,
            method=request.method,
            path=target_path,
            headers=headers,
            body=body,
            params=params
        )
        
        # Return response data
        return {
            "content": response.content,
            "status_code": response.status_code,
            "headers": dict(response.headers)
        }