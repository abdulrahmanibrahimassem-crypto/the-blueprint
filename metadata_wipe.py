from PIL import Image

def wipe_metadata(input_image_path, output_image_path):
    try:
        # Open the original image
        original_image = Image.open(input_image_path)
        
        # Create a new image data object without the EXIF metadata
        data = list(original_image.getdata())
        clean_image = Image.new(original_image.mode, original_image.size)
        clean_image.putdata(data)
        
        # Save the clean image
        clean_image.save(output_image_path)
        print(f"[+] Success! Metadata completely wiped. Clean image saved as: {output_image_path}")
        
    except Exception as e:
        print(f"[-] System Bug detected during wipe: {e}")

# We will take the same image and create a safe version of it
input_file = "test_image.jpg"
output_file = "safe_image.jpg"

wipe_metadata(input_file, output_file)
