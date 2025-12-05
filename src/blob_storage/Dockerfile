# Use an official tiny web server image
FROM nginx:alpine

# Copy your static site into nginx's default public folder
COPY ./files /usr/share/nginx/html

# Expose port 80 for web traffic
EXPOSE 80

# Default command is already `nginx -g 'daemon off;'` in this image
