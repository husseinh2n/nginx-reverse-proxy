import requests
import subprocess
import time
import pytest
import os

# Define the base URL and port for Nginx, consistent with conftest.py
BASE_URL = "http://localhost"
NGINX_PORT = 80

def test_nginx_backend_health(compose_up_down):
    """
    Verifies the happy path:
    1. Nginx container is accessible.
    2. The reverse proxy correctly routes traffic to the backend.
    3. The backend application responds with the expected content.
    """
    print(f"\n--- Test: Nginx and Backend Health Check ---")
    target_url = f"{BASE_URL}:{NGINX_PORT}/"
    print(f"Attempting to access Nginx reverse proxy at {target_url}")
    
    response = requests.get(target_url)

    # Assert that the request was successful (HTTP 200 OK)
    assert response.status_code == 200, \
        f"Expected status code 200 from Nginx, but got {response.status_code}. Response: {response.text}"
    
    # Assert that the response content is from the backend application
    expected_content = "Hello from the backend!"
    assert expected_content in response.text, \
        f"Expected '{expected_content}' in response, but got: {response.text}"
    
    print(f"SUCCESS: Nginx reverse proxy is working correctly and serving content from the backend.")

def test_backend_unavailable_nginx_error(compose_up_down):
    """
    Verifies a failure case:
    1. The backend service is stopped.
    2. Nginx, acting as a reverse proxy, returns a 502 Bad Gateway error
       when attempting to access the backend through it.
    3. The backend service is restarted to ensure a clean state for subsequent runs/teardown.
    """
    print(f"\n--- Test: Backend Unavailable (Nginx 502 Error) ---")
    
    # Ensure we are in the directory containing docker-compose.yml
    # This assumes tests/is a subdirectory of the project root.
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    os.chdir(project_root)

    print("Stopping 'backend' service...")
    # Stop the backend container using docker compose
    subprocess.run(["docker", "compose", "stop", "backend"], check=True, capture_output=True, text=True)
    
    # Give Nginx some time to detect that the backend is down
    print("Waiting for Nginx to detect backend unavailability (5 seconds)...")
    time.sleep(5) 

    target_url = f"{BASE_URL}:{NGINX_PORT}/"
    print(f"Attempting to access Nginx reverse proxy at {target_url} after backend stop")
    
    response = requests.get(target_url)

    # Assert that Nginx returns a 502 Bad Gateway error
    assert response.status_code == 502, \
        f"Expected status code 502 (Bad Gateway) from Nginx, but got {response.status_code}. Response: {response.text}"
    
    # Assert that the response content indicates a bad gateway or connection issue
    # Nginx's default 502 page usually contains "502 Bad Gateway"
    assert "502 Bad Gateway" in response.text or "connection refused" in response.text.lower(), \
        f"Expected '502 Bad Gateway' or similar error message in response, but got: {response.text}"
    
    print(f"SUCCESS: Nginx correctly returned 502 Bad Gateway when the backend was unavailable.")

    # Bring the backend service back up for a clean state and for the teardown fixture
    print("Starting 'backend' service again for clean teardown...")
    subprocess.run(["docker", "compose", "start", "backend"], check=True, capture_output=True, text=True)
    
    # Give the backend time to restart and become available
    print("Waiting for backend to restart (5 seconds)...")
    time.sleep(5) 
    
    # Optional: Verify the backend is accessible again after restart
    print(f"Verifying backend is accessible again via Nginx at {target_url}")
    response_after_restart = requests.get(target_url)
    assert response_after_code := response_after_restart.status_code == 200, \
        f"Backend did not restart correctly, expected 200, got {response_after_code}. Response: {response_after_restart.text}"
    assert "Hello from the backend!" in response_after_restart.text, \
        f"Backend did not return expected content after restart: {response_after_restart.text}"
    print("Backend service restarted successfully and is responsive.")