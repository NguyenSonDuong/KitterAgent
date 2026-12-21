import uvicorn
from fastapi import FastAPI

from api.api_application import ApiApplication
from bootstrapper import Bootstrapper
from interfaces.i_config_service import IConfigService


def create_app() -> FastAPI:
    """
    Bootstraps the DI container and returns the configured FastAPI application.

    Args:
        None.

    Returns:
        The initialized FastAPI application instance.
    """
    provider = Bootstrapper.build_provider()
    api_app = provider.get_service(ApiApplication)
    return api_app.app


app = create_app()


if __name__ == "__main__":
    di_provider = Bootstrapper.build_provider()
    server_config = di_provider.get_service(IConfigService).get_config().server
    uvicorn.run(
        "main:app",
        host=server_config.host,
        port=server_config.port,
        reload=False,
    )
