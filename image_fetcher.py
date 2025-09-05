import requests
import os
import re
from urllib.parse import urlparse

def download_image(url, save_dir="Fetched_Images", max_size_mb=10):
    """Downloads an image from a URL with security checks."""
    try:
        # Sanitize filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_image.jpg"
        
        # Remove weird looking characters
        filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
        
        if not filename:
            print(f"✗ Invalid filename after sanitization for URL: {url}")
            return

        filepath = os.path.join(save_dir, filename)

        # Prevent duplicate downloads by using filename checking
        if os.path.exists(filepath):
            print(f"ℹ️  Image already exists: {filename}")
            return

        # streaming request to check headers before downloading content
        with requests.get(url, stream=True, timeout=10) as response:
            response.raise_for_status()

            #  Content-Type validation
            content_type = response.headers.get('Content-Type')
            if not content_type or not content_type.startswith('image/'):
                print(f"✗ Skipped: Not an image ({content_type}) for URL: {url}")
                return

            #  File size limit
            content_length = response.headers.get('Content-Length')
            if content_length:
                size_bytes = int(content_length)
                if size_bytes > max_size_mb * 1024 * 1024:
                    print(f"✗ Skipped: File size exceeds {max_size_mb}MB for URL: {url}")
                    return
            
            # Download and save
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ An error occurred for {url}: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user
    urls_input = input("Please enter image URLs, separated by spaces: ")
    urls = [url.strip() for url in urls_input.split(' ')]
    
    # Create directory if it doesn't exist
    os.makedirs("Yay_Images", exist_ok=True)
    
    for url in urls:
        if url:
            download_image(url)
    

if __name__ == "__main__":
    main()
