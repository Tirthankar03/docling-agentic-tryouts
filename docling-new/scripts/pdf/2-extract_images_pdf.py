# Import required libraries
import fitz  # PyMuPDF
import requests  # For downloading the PDF
import tempfile  # For creating a temporary file
import os  # For file cleanup
from PIL import Image  # For image processing
import io  # For handling image bytes


# Helper function to get PDF document
def get_pdf_doc(pdf_path):
    if pdf_path.startswith("http"):
        response = requests.get(pdf_path, stream=True, verify=False)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            for chunk in response.iter_content(chunk_size=8192):
                temp_file.write(chunk)
            temp_pdf_path = temp_file.name
        return fitz.open(temp_pdf_path), temp_pdf_path
    else:
        return fitz.open(pdf_path), None


# Main function to extract and merge images with correct ordering
def extract_images_from_pdf(pdf_path):
    """
    Extract images from each page of a PDF, merging tiles if applicable, in correct order.

    Parameters:
    - pdf_path (str): Path to the input PDF file or URL.

    Returns:
    - list: List of dictionaries with merged image data and page number.
    """
    doc, temp_path = get_pdf_doc(pdf_path)
    raw_image_list = []

    # Step 1: Collect all images with their bounding boxes
    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)
        image_infos = page.get_images(full=True)
        for img_index, img_info in enumerate(image_infos):
            xref = img_info[0]
            image_dict = doc.extract_image(xref)
            if image_dict:
                # Get the bounding box of the image on the page
                try:
                    # PyMuPDF 1.18.0+ uses get_image_bbox
                    bbox = page.get_image_bbox(img_info)
                    y_position = bbox.y0  # Top y-coordinate for ordering
                except Exception as e:
                    print(
                        f"Could not get bbox for xref {xref} on page {page_num + 1}: {e}"
                    )
                    y_position = 0  # Fallback if bbox fails

                img = Image.open(io.BytesIO(image_dict["image"]))
                raw_image_list.append(
                    {
                        "page_number": page_num + 1,
                        "image_data": image_dict["image"],
                        "ext": image_dict["ext"],
                        "width": img.width,
                        "height": img.height,
                        "xref": xref,
                        "y_position": y_position,  # For ordering
                    }
                )

    # Step 2: Merge images by page if they appear to be tiles
    merged_images = []
    from collections import defaultdict

    page_images = defaultdict(list)

    # Group images by page
    for img in raw_image_list:
        page_images[img["page_number"]].append(img)

    # Process each page's images
    for page_num, imgs in page_images.items():
        if len(imgs) == 1:
            # Single image, no merging needed
            merged_images.append(
                {
                    "page_number": page_num,
                    "image_data": imgs[0]["image_data"],
                    "ext": imgs[0]["ext"],
                }
            )
        else:
            # Check if images are tiles (same width, small height, sequential)
            widths = [img["width"] for img in imgs]
            heights = [img["height"] for img in imgs]
            if len(set(widths)) == 1 and max(heights) < 200:  # Heuristic for tiles
                total_height = sum(heights)
                merged_img = Image.new("RGB", (widths[0], total_height))
                # Sort by y_position (top to bottom)
                sorted_imgs = sorted(imgs, key=lambda x: x["y_position"])
                y_offset = 0
                for img in sorted_imgs:
                    img_pil = Image.open(io.BytesIO(img["image_data"])).convert("RGB")
                    merged_img.paste(img_pil, (0, y_offset))
                    y_offset += img["height"]
                # Save merged image to bytes
                img_byte_arr = io.BytesIO()
                merged_img.save(img_byte_arr, format=imgs[0]["ext"].upper())
                merged_images.append(
                    {
                        "page_number": page_num,
                        "image_data": img_byte_arr.getvalue(),
                        "ext": imgs[0]["ext"],
                    }
                )
            else:
                # Multiple distinct images, keep separate
                for img in imgs:
                    merged_images.append(
                        {
                            "page_number": page_num,
                            "image_data": img["image_data"],
                            "ext": img["ext"],
                        }
                    )

    doc.close()
    if temp_path:
        os.unlink(temp_path)
    return merged_images


# Set the input PDF URL
input_file = "./2024_sst_10_filtered.pdf"


# Run the function and inspect results
try:
    images = extract_images_from_pdf(input_file)
    if images:
        print(f"\nFound {len(images)} images in the PDF:")
        for i, img in enumerate(images):
            img_pil = Image.open(io.BytesIO(img["image_data"]))
            print(
                f"Image {i + 1}: Page {img['page_number']}, {img_pil.width}x{img_pil.height}, Ext: {img['ext']}"
            )
            output_filename = f"image_page{img['page_number']}_{i + 1}.{img['ext']}"
            with open(output_filename, "wb") as img_file:
                img_file.write(img["image_data"])
            print(f"Saved as {output_filename}")
    else:
        print("No images found in the PDF.")
except Exception as e:
    print(f"An error occurred: {e}")
