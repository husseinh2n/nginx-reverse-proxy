# Import the Flask framework and the request object
from flask import Flask, request

# Create a Flask application instance
app = Flask(__name__)

# Define a route for the root URL ('/')
@app.route('/')
def hello():
    # This function will be executed when a request comes to the root URL
    # It returns a simple string indicating it's from the backend
    # It also shows the path requested and the remote IP address, which will be Nginx's IP within the Docker network
    return f"Hello from the backend! You hit {request.path} from {request.remote_addr}"

# This ensures the Flask development server runs only when the script is executed directly
if __name__ == '__main__':
    # Run the Flask application
    # 'host='0.0.0.0'' makes the server accessible from any IP address (including other Docker containers)
    # 'port=5000' specifies the port the Flask app will listen on
    app.run(host='0.0.0.0', port=5000)