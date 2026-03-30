import requests
import time
import subprocess
import pytest
import os

# Define the base URL and port for Nginx
BASE_URL = "http://localhost"
NGINX_PORT = 80

def wait_for_service(url, timeout=60, interval=1):
    """
    Waits for a service at the given URL to become available and return a 200 OK status.
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url)
            if response.status_code == 200:
                print(f"Service at {url} is ready.")
                return True
        except requests.exceptions.ConnectionError:
            pass # Service not yet available, continue waiting
        except Exception as e:
            print(f"An unexpected error occurred while waiting for {url}: {e}")
            pass
        
        print(f"Waiting for service at {url}...")
        time.sleep(interval)
    raise TimeoutError(f"Service at {url} did not become ready within {timeout} seconds.")

@pytest.fixture(scope="module")
def compose_up_down():
    """
    Pytest fixture to set up and tear down the Docker Compose environment.
    It builds images, starts containers, waits for Nginx to be ready,
    runs the tests, and then stops and removes containers.
    """
    print("\n--- Setting up Docker Compose environment ---")
    
    # Ensure we are in the directory containing docker-compose.yml
    # This assumes tests/ is a subdirectory of the project root.
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    os.chdir(project_root)

    try:
        # Build images
        print("Building Docker images...")
        subprocess.run(["docker", "compose", "build"], check=True, capture_output=True, text=True)
        
        # Start containers in detached mode
        print("Starting Docker Compose services...")
        subprocess.run(["docker", "compose", "up", "-d"], check=True, capture_output=True, text=True)

        # Wait for Nginx to be ready and accessible
        nginx_full_url = f"{BASE_URL}:{NGINX_PORT}"
        print(f"Waiting for Nginx service at {nginx_full_url}...")
        wait_for_service(nginx_full_url)

        # Give the backend a moment to fully initialize after Nginx is up.
        # While Nginx might be up, the backend might still be starting.
        print("Giving backend a moment to initialize after Nginx is ready...")
        time.sleep(5) 

        yield # This is where the tests will be executed

    finally:
        print("\n--- Tearing down Docker Compose environment ---")
        # Stop and remove containers, networks, and volumes
        subprocess.run(["docker", "compose", "down", "-v"], check=True, capture_output=True, text=True)
        print("Docker Compose environment torn down.")