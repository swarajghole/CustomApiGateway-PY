from pydantic_settings import BaseSettings
from typing import List
import json

class Settings(BaseSettings):
    app_name: str = "FastAPI Gateway"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Gateway configuration
    routes_config_file: str = "routes.json"
    
    class Config:
        env_file = ".env"

# Default configuration
def load_default_config():
    return {
        "routes": [
            {
                "path": "/users",
                "methods": ["GET", "POST", "PUT", "DELETE"],
                "service": "user-service",
                "strip_path": True,
                "path_match": "prefix"
            },
            {
                "path": "/products",
                "methods": ["GET", "POST", "PUT", "DELETE"],
                "service": "product-service", 
                "strip_path": True,
                "path_match": "prefix"
            },
            {
                "path": "/orders",
                "methods": ["GET", "POST", "PUT", "DELETE"],
                "service": "order-service",
                "strip_path": True,
                "path_match": "prefix"
            }
        ],
        "services": {
            "user-service": {
                "name": "user-service",
                "base_urls": ["http://localhost:8001", "http://localhost:8002"],
                "load_balancing": "round_robin",
                "health_check_endpoint": "/health",
                "timeout": 30,
                "max_retries": 3
            },
            "product-service": {
                "name": "product-service", 
                "base_urls": ["http://localhost:8003", "http://localhost:8004"],
                "load_balancing": "round_robin",
                "health_check_endpoint": "/health",
                "timeout": 30,
                "max_retries": 3
            },
            "order-service": {
                "name": "order-service",
                "base_urls": ["http://localhost:8005", "http://localhost:8006"],
                "load_balancing": "round_robin", 
                "health_check_endpoint": "/health",
                "timeout": 30,
                "max_retries": 3
            }
        },
        "global_timeout": 60,
        "cors_origins": ["*"]
    }

settings = Settings()