from app.core.gateway import APIGateway
from app.config.settings import settings
import uvicorn

# Create gateway instance
gateway = APIGateway()
app = gateway.get_app()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning"
    )