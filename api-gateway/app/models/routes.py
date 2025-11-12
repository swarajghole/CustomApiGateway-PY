from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Any, Optional
from enum import Enum

class LoadBalancingStrategy(str, Enum):
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RANDOM = "random"

class ServiceConfig(BaseModel):
    name: str
    base_urls: List[str]
    load_balancing: LoadBalancingStrategy = LoadBalancingStrategy.ROUND_ROBIN
    health_check_endpoint: str = "/health"
    timeout: int = 30
    max_retries: int = 3

class RouteConfig(BaseModel):
    path: str
    methods: List[str] = ["GET", "POST", "PUT", "DELETE", "PATCH"]
    service: str
    strip_path: bool = True
    path_match: str = "prefix"  # "prefix" or "exact"

class GatewayConfig(BaseModel):
    routes: List[RouteConfig]
    services: Dict[str, ServiceConfig]
    global_timeout: int = 60
    rate_limiting: Optional[Dict[str, Any]] = None
    cors_origins: List[str] = ["*"]