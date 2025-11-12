from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse
import json
import os
from app.models.routes import GatewayConfig
from app.core.router import Router
from app.config.settings import load_default_config
from pathlib import Path
class APIGateway:
    def __init__(self):
        self.app = FastAPI(title="Custom API Gateway")
        self.router = None
        self.setup_middleware()
        self.setup_routes()
        
    def setup_middleware(self):
        """Setup CORS and other middleware"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def load_config(self) -> GatewayConfig:
        """Load gateway configuration"""
        try:
            # Try to load from file first
            routes_path = Path(os.getcwd()).rglob("routes.json")
            all_routes_files = list(routes_path)[0]
            if all_routes_files:
                with open(all_routes_files, "r") as f:
                    config_data = json.load(f)
            else:
                # Use default configuration
                config_data = load_default_config()
                
            return GatewayConfig(**config_data)
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration: {str(e)}")
    
    def setup_routes(self):
        """Setup gateway routes"""
        # Load configuration
        config = self.load_config()
        self.router = Router(config)
        
        @self.app.get("/health")
        async def health_check():
            return {"status": "healthy", "service": "api-gateway"}
        
        @self.app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
        async def gateway_proxy(request: Request, path: str):
            """Main gateway proxy endpoint"""
            try:
                result = await self.router.route_request(request)
                
                # Create response
                response = Response(
                    content=result["content"],
                    status_code=result["status_code"],
                    headers=result["headers"]
                )
                return response
                
            except HTTPException as e:
                return JSONResponse(
                    status_code=e.status_code,
                    content={"detail": e.detail}
                )
            except Exception as e:
                return JSONResponse(
                    status_code=500,
                    content={"detail": f"Internal gateway error: {str(e)}"}
                )
    
    def get_app(self) -> FastAPI:
        return self.app