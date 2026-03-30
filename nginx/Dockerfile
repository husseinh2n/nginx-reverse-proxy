# Use a stable, lightweight Nginx base image
# 'stable-alpine' is a good choice for production due to its small size
FROM nginx:stable-alpine

# Copy our custom Nginx configuration file into the container
# This file will overwrite the default Nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Document that the container listens on port 80
# This is for informational purposes; 'ports' in docker-compose.yml handles the actual mapping
EXPOSE 80

# Command to run Nginx in the foreground
# This is necessary for Docker containers, as the main process must stay alive
CMD ["nginx", "-g", "daemon off;"]