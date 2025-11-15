# script to extract required pages from a input pdf

# Import required libraries
import fitz  # PyMuPDF
import requests  # For downloading the PDF
import tempfile  # For creating a temporary file
import os  # For file cleanup
import warnings

warnings.filterwarnings(
    "ignore", category=requests.packages.urllib3.exceptions.InsecureRequestWarning
)


# # Define the unified function to extract pages with an end limit
# def extract_pages_to_new_pdf(input_pdf_path, output_pdf_path, pages_to_extract=None, odd=True, omit=None, end=None):
#     """
#     Extract pages from a PDF based on specific pages or odd/even criteria, with options to omit pages and set an end limit.

#     Parameters:
#     - input_pdf_path (str): Path to the input PDF file or URL.
#     - output_pdf_path (str): Path where the new PDF will be saved.
#     - pages_to_extract (list, optional): List of specific page numbers to extract (1-based indexing).
#                                         If provided, overrides odd/even logic. Default is None.
#     - odd (bool): If True, extract odd-numbered pages; if False, extract even-numbered pages.
#                   Ignored if pages_to_extract is provided. Default is True.
#     - omit (list, optional): List of page numbers (1-based indexing) to omit from extraction.
#                              Ignored if pages_to_extract is provided. Default is None.
#     - end (int, optional): Maximum page number (1-based indexing) to include. Pages beyond this are excluded.
#                            Default is None (no limit).
#     """
#     # Handle omit parameter
#     if omit is None:
#         omit = []

#     # Check if input is a URL and download it if so
#     if input_pdf_path.startswith("http"):
#         response = requests.get(input_pdf_path, stream=True, verify=False)
#         response.raise_for_status()
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
#             for chunk in response.iter_content(chunk_size=8192):
#                 temp_file.write(chunk)
#             temp_pdf_path = temp_file.name
#     else:
#         temp_pdf_path = input_pdf_path

#     # Open the input PDF
#     input_doc = fitz.open(temp_pdf_path)
#     total_pages = input_doc.page_count
#     print(f"Total pages in PDF: {total_pages}")

#     # Validate end parameter if provided
#     if end is not None:
#         if end < 1 or end > total_pages:
#             input_doc.close()
#             raise ValueError(f"End page {end} is out of range. Document has {total_pages} pages.")
#         print(f"End limit set to page: {end}")
#     else:
#         print("No end limit set.")

#     # Determine pages to extract
#     if pages_to_extract is not None:
#         # Mode 1: Extract specific pages (ignore odd and omit)
#         final_pages_to_extract = pages_to_extract
#         print("Mode: Extracting specific pages.")
#     else:
#         # Mode 2: Extract odd/even pages with omissions
#         if odd:
#             pages_to_extract = [i for i in range(1, total_pages + 1) if i % 2 != 0]  # Odd pages
#             print("Mode: Extracting odd pages.")
#         else:
#             pages_to_extract = [i for i in range(1, total_pages + 1) if i % 2 == 0]  # Even pages
#             print("Mode: Extracting even pages.")
#         # Remove pages specified in omit
#         final_pages_to_extract = [page for page in pages_to_extract if page not in omit]
#         print(f"After omitting pages {omit}: {final_pages_to_extract}")

#     # Apply end limit if specified
#     if end is not None:
#         final_pages_to_extract = [page for page in final_pages_to_extract if page <= end]
#         print(f"After applying end limit ({end}): {final_pages_to_extract}")

#     # Convert 1-based page numbers to 0-based indices for PyMuPDF
#     page_indices = [page_num - 1 for page_num in final_pages_to_extract]

#     # Validate page numbers
#     for page_num in page_indices:
#         if page_num < 0 or page_num >= total_pages:
#             input_doc.close()
#             raise ValueError(f"Page {page_num + 1} is out of range. Document has {total_pages} pages.")

#     # Create a new empty PDF document
#     output_doc = fitz.open()

#     # Insert the specified pages into the new document
#     for page_num in page_indices:
#         output_doc.insert_pdf(input_doc, from_page=page_num, to_page=page_num)

#     # Save the new PDF
#     output_doc.save(output_pdf_path)
#     print(f"New PDF saved as '{output_pdf_path}' with pages {final_pages_to_extract}")

#     # Close both documents
#     input_doc.close()
#     output_doc.close()

#     # Clean up temporary file if it was a URL
#     if input_pdf_path.startswith("http"):
#         os.unlink(temp_pdf_path)

# Define the unified function to extract pages with an end limit and include option


# def extract_pages_to_new_pdf(input_pdf_path, output_pdf_path, pages_to_extract=None, odd=True, omit=None, include=None, end=None):
#     """
#     Extract pages from a PDF based on specific pages or odd/even criteria, with options to omit, include, and set an end limit.

#     Parameters:
#     - input_pdf_path (str): Path to the input PDF file or URL.
#     - output_pdf_path (str): Path where the new PDF will be saved.
#     - pages_to_extract (list, optional): List of specific page numbers to extract (1-based indexing).
#                                         If provided, overrides odd/even logic. Default is None.
#     - odd (bool): If True, extract odd-numbered pages; if False, extract even-numbered pages.
#                   Ignored if pages_to_extract is provided. Default is True.
#     - omit (list, optional): List of page numbers (1-based indexing) to omit from extraction.
#                              Ignored if pages_to_extract is provided. Default is None.
#     - include (list, optional): List of page numbers (1-based indexing) to include in extraction.
#                                 Only used in odd/even mode. Default is None.
#     - end (int, optional): Maximum page number (1-based indexing) to include. Pages beyond this are excluded.
#                            Default is None (no limit).
#     """
#     # Handle omit and include parameters
#     if omit is None:
#         omit = []
#     if include is None:
#         include = []

#     # Check if input is a URL and download it if so
#     if input_pdf_path.startswith("http"):
#         response = requests.get(input_pdf_path, stream=True, verify=False)
#         response.raise_for_status()
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
#             for chunk in response.iter_content(chunk_size=8192):
#                 temp_file.write(chunk)
#             temp_pdf_path = temp_file.name
#     else:
#         temp_pdf_path = input_pdf_path

#     # Open the input PDF
#     input_doc = fitz.open(temp_pdf_path)
#     total_pages = input_doc.page_count
#     print(f"Total pages in PDF: {total_pages}")

#     # Validate end parameter if provided
#     if end is not None:
#         if end < 1 or end > total_pages:
#             input_doc.close()
#             raise ValueError(f"End page {end} is out of range. Document has {total_pages} pages.")
#         print(f"End limit set to page: {end}")
#     else:
#         print("No end limit set.")

#     # Determine pages to extract
#     if pages_to_extract is not None:
#         # Mode 1: Extract specific pages (ignore odd, omit, and include)
#         final_pages_to_extract = pages_to_extract
#         print("Mode: Extracting specific pages.")
#     else:
#         # Mode 2: Extract odd/even pages with omissions and inclusions
#         if odd:
#             pages_to_extract = [i for i in range(1, total_pages + 1) if i % 2 != 0]  # Odd pages
#             print("Mode: Extracting odd pages.")
#         else:
#             pages_to_extract = [i for i in range(1, total_pages + 1) if i % 2 == 0]  # Even pages
#             print("Mode: Extracting even pages.")

#         # Remove pages specified in omit
#         pages_after_omit = [page for page in pages_to_extract if page not in omit]
#         print(f"After omitting pages {omit}: {pages_after_omit}")

#         # Add pages specified in include
#         final_pages_to_extract = list(set(pages_after_omit + include))  # Combine and remove duplicates
#         print(f"After including pages {include}: {final_pages_to_extract}")

#     # Apply end limit if specified
#     if end is not None:
#         final_pages_to_extract = [page for page in final_pages_to_extract if page <= end]
#         print(f"After applying end limit ({end}): {final_pages_to_extract}")

#     # Sort the final list for clarity
#     final_pages_to_extract.sort()
#     print(f"Final pages to extract (sorted): {final_pages_to_extract}")

#     # Convert 1-based page numbers to 0-based indices for PyMuPDF
#     page_indices = [page_num - 1 for page_num in final_pages_to_extract]

#     # Validate page numbers
#     for page_num in page_indices:
#         if page_num < 0 or page_num >= total_pages:
#             input_doc.close()
#             raise ValueError(f"Page {page_num + 1} is out of range. Document has {total_pages} pages.")

#     # Create a new empty PDF document
#     output_doc = fitz.open()

#     # Insert the specified pages into the new document
#     for page_num in page_indices:
#         output_doc.insert_pdf(input_doc, from_page=page_num, to_page=page_num)

#     # Save the new PDF
#     output_doc.save(output_pdf_path)
#     print(f"New PDF saved as '{output_pdf_path}' with pages {final_pages_to_extract}")

#     # Close both documents
#     input_doc.close()
#     output_doc.close()

#     # Clean up temporary file if it was a URL
#     if input_pdf_path.startswith("http"):
#         os.unlink(temp_pdf_path)


# input_file = "scripts/pdf/Geography_SrSec_2024-25.pdf"  # Local file
# output_file = "Geography_SrSec_2024-25_filtered.pdf"
# # pages_to_extract = None  # Use odd/even mode
# # odd = True  # Extract odd pages
# # omit = [1]
# include = [6, 7 , 8 , 9]
# # end = 9

# # Run the function for odd pages with omissions
# try:
#     extract_pages_to_new_pdf(input_file, output_file,include=include, odd=odd, omit=omit, end=end)
# except Exception as e:
#     print(f"An error occurred: {e}")


def extract_pages_to_new_pdf(
    input_pdf_path,
    output_pdf_path,
    pages_to_extract=None,
    odd=None,
    omit=None,
    include=None,
    end=None,
):
    """
    Extract pages from a PDF based on specific pages, odd/even criteria, or an include list, with options to omit and set an end limit.

    Parameters:
    - input_pdf_path (str): Path to the input PDF file or URL.
    - output_pdf_path (str): Path where the new PDF will be saved.
    - pages_to_extract (list, optional): List of specific page numbers to extract (1-based indexing).
                                        If provided, overrides all other logic. Default is None.
    - odd (bool, optional): If True, extract odd-numbered pages; if False, extract even-numbered pages.
                            If None, odd/even mode is skipped unless include/omit are used. Default is None.
    - omit (list, optional): List of page numbers (1-based indexing) to omit from extraction.
                             Default is None.
    - include (list, optional): List of page numbers (1-based indexing) to include in extraction.
                                Can be used alone or with odd/even mode. Default is None.
    - end (int, optional): Maximum page number (1-based indexing) to include. Pages beyond this are excluded.
                           Default is None (no limit).
    """
    # Handle None defaults
    if omit is None:
        omit = []
    if include is None:
        include = []

    # Check if input is a URL and download it if so
    if input_pdf_path.startswith("http"):
        response = requests.get(input_pdf_path, stream=True, verify=False)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            for chunk in response.iter_content(chunk_size=8192):
                temp_file.write(chunk)
            temp_pdf_path = temp_file.name
    else:
        temp_pdf_path = input_pdf_path

    # Open the input PDF
    input_doc = fitz.open(temp_pdf_path)
    total_pages = input_doc.page_count
    print(f"Total pages in PDF: {total_pages}")

    # Validate end parameter if provided
    if end is not None:
        if end < 1 or end > total_pages:
            input_doc.close()
            raise ValueError(
                f"End page {end} is out of range. Document has {total_pages} pages."
            )
        print(f"End limit set to page: {end}")

    # Determine pages to extract
    if pages_to_extract is not None:
        # Mode 1: Extract specific pages (ignore all other parameters)
        final_pages_to_extract = pages_to_extract
        print("Mode: Extracting specific pages from pages_to_extract.")
    elif include and not odd and not omit and end is None:
        # Mode 2: Extract only pages from include if no other filters are provided
        final_pages_to_extract = include
        print("Mode: Extracting only pages from include list.")
    else:
        # Mode 3: Odd/even mode with omit/include/end filters
        if odd is None:
            odd = True  # Default to odd if odd/even mode is implied but not specified
        if odd:
            pages_to_extract = [
                i for i in range(1, total_pages + 1) if i % 2 != 0
            ]  # Odd pages
            print("Mode: Extracting odd pages.")
        else:
            pages_to_extract = [
                i for i in range(1, total_pages + 1) if i % 2 == 0
            ]  # Even pages
            print("Mode: Extracting even pages.")

        # Remove pages specified in omit
        pages_after_omit = [page for page in pages_to_extract if page not in omit]
        print(f"After omitting pages {omit}: {pages_after_omit}")

        # Add pages specified in include
        final_pages_to_extract = list(
            set(pages_after_omit + include)
        )  # Combine and remove duplicates
        print(f"After including pages {include}: {final_pages_to_extract}")

    # Apply end limit if specified
    if end is not None:
        final_pages_to_extract = [
            page for page in final_pages_to_extract if page <= end
        ]
        print(f"After applying end limit ({end}): {final_pages_to_extract}")

    # Sort the final list for clarity
    final_pages_to_extract.sort()
    print(f"Final pages to extract (sorted): {final_pages_to_extract}")

    # Convert 1-based page numbers to 0-based indices for PyMuPDF
    page_indices = [page_num - 1 for page_num in final_pages_to_extract]

    # Validate page numbers
    for page_num in page_indices:
        if page_num < 0 or page_num >= total_pages:
            input_doc.close()
            raise ValueError(
                f"Page {page_num + 1} is out of range. Document has {total_pages} pages."
            )

    # Create a new empty PDF document
    output_doc = fitz.open()

    # Insert the specified pages into the new document
    for page_num in page_indices:
        output_doc.insert_pdf(input_doc, from_page=page_num, to_page=page_num)

    # Save the new PDF
    output_doc.save(output_pdf_path)
    print(f"New PDF saved as '{output_pdf_path}' with pages {final_pages_to_extract}")

    # Close both documents
    input_doc.close()
    output_doc.close()

    # Clean up temporary file if it was a URL
    if input_pdf_path.startswith("http"):
        os.unlink(temp_pdf_path)


# Your script
input_file = "/home/aun1x/freelance_AI/docling-new/pyq/class 10/science/2025 31-6-1 Set 1_2025-unfiltered.pdf"  # Local file
output_file = "/home/aun1x/freelance_AI/docling-new/pyq/class 10/science/filtered/2025 31-6-1 Set 1_2025.pdf"

# include = [5, 6, 7]  # Only extract these pages

odd = True  # Extract odd pages
omit = [1]
end = 31

# Run the function with only include
try:
    extract_pages_to_new_pdf(input_file, output_file, omit=omit, odd=odd, end=end)
    # extract_pages_to_new_pdf(input_file, output_file, include=include)
    # extract_pages_to_new_pdf(
    #     input_file, output_file, include=include, odd=odd, omit=omit, end=end
    # )
except Exception as e:
    print(f"An error occurred: {e}")
