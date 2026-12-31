import pytest
from docker.errors import APIError
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import HttpWaitStrategy

SERVER_IMAGE = "ghcr.io/zipreport/zipreport-server:3.1.0"
SERVER_PORT = 6543
# zipreport-server 3.x requires a key with at least 32 characters
SERVER_API_KEY = "zipreport-test-suite-api-key-0123456789"


def start_container(container, attempts=5):
    # rootless docker can pick a random host port that is already taken
    for attempt in range(1, attempts + 1):
        try:
            return container.start()
        except APIError as e:
            if attempt == attempts or "address already in use" not in str(e):
                raise


@pytest.fixture(scope="session")
def api_key():
    return SERVER_API_KEY


@pytest.fixture(scope="session")
def api_url(api_key):
    container = (
        DockerContainer(SERVER_IMAGE)
        .with_env("ZIPREPORT_API_KEY", api_key)
        .with_exposed_ports(SERVER_PORT)
        # unauthenticated requests are rejected with 401 once the server is up
        .waiting_for(HttpWaitStrategy(SERVER_PORT).for_status_code(401))
    )
    try:
        start_container(container)
        yield "http://{}:{}".format(container.get_container_host_ip(), container.get_exposed_port(SERVER_PORT))
    finally:
        container.stop()
