# import logging
# import time
# from pathlib import Path
# from docling_core.types.doc import ImageRefMode, PictureItem, TableItem
# from docling.datamodel.base_models import FigureElement, InputFormat, Table
# from docling.datamodel.pipeline_options import PdfPipelineOptions
# from docling.document_converter import DocumentConverter, PdfFormatOption


# _log = logging.getLogger(__name__)

# IMAGE_RESOLUTION_SCALE = 2.0

# def main():
#     logging.basicConfig(level=logging.INFO)

#     input_doc_path = Path("./2024_sst_10_filtered.pdf")
#     output_dir = Path("scratch")

#     # Important: For operating with page images, we must keep them, otherwise the DocumentConverter
#     # will destroy them for cleaning up memory.
#     # This is done by setting PdfPipelineOptions.images_scale, which also defines the scale of images.
#     # scale=1 correspond of a standard 72 DPI image
#     # The PdfPipelineOptions.generate_* are the selectors for the document elements which will be enriched
#     # with the image field
#     pipeline_options = PdfPipelineOptions()
#     pipeline_options.images_scale = IMAGE_RESOLUTION_SCALE
#     # pipeline_options.generate_page_images = True
#     pipeline_options.generate_picture_images = True

#     doc_converter = DocumentConverter(
#         format_options={
#             InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
#         }
#     )

#     start_time = time.time()

#     conv_res = doc_converter.convert(input_doc_path)

#     output_dir.mkdir(parents=True, exist_ok=True)
#     doc_filename = conv_res.input.file.stem

#     # Save page images
#     # for page_no, page in conv_res.document.pages.items():
#     #     page_no = page.page_no
#     #     page_image_filename = output_dir / f"{doc_filename}-{page_no}.png"
#     #     with page_image_filename.open("wb") as fp:
#     #         page.image.pil_image.save(fp, format="PNG")

#     # Save images of figures and tables
#     table_counter = 0
#     picture_counter = 0
#     for element, _level in conv_res.document.iterate_items():
#         # if isinstance(element, TableItem):
#         #     table_counter += 1
#         #     element_image_filename = (
#         #         output_dir / f"{doc_filename}-table-{table_counter}.png"
#         #     )
#         #     with element_image_filename.open("wb") as fp:
#         #         element.get_image(conv_res.document).save(fp, "PNG")

#         if isinstance(element, PictureItem):
#             picture_counter += 1
#             element_image_filename = (
#                 output_dir / f"{doc_filename}-picture-{picture_counter}.png"
#             )
#             with element_image_filename.open("wb") as fp:
#                 element.get_image(conv_res.document).save(fp, "PNG")

#     # Save markdown with embedded pictures
#     # md_filename = output_dir / f"{doc_filename}-with-images.md"
#     # conv_res.document.save_as_markdown(md_filename, image_mode=ImageRefMode.EMBEDDED)

#     # # Save markdown with externally referenced pictures
#     md_filename = output_dir / f"{doc_filename}-with-image-refs.md"
#     conv_res.document.save_as_markdown(md_filename, image_mode=ImageRefMode.REFERENCED)

#     # # Save HTML with externally referenced pictures
#     # html_filename = output_dir / f"{doc_filename}-with-image-refs.html"
#     # conv_res.document.save_as_html(html_filename, image_mode=ImageRefMode.REFERENCED)

#     end_time = time.time() - start_time

#     _log.info(f"Document converted and figures exported in {end_time:.2f} seconds.")



# if __name__ == "__main__":
#     main()d

import logging
import time
from pathlib import Path
from docling_core.types.doc.document import PictureItem
from docling_core.types.doc.base import ImageRefMode
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
import re

_log = logging.getLogger(__name__)

IMAGE_RESOLUTION_SCALE = 2.0

def main():
    logging.basicConfig(level=logging.INFO)

    input_doc_path = Path("./2024_sst_10_filtered.pdf")
    output_dir = Path("scratch")

    # Configure pipeline options for images
    pipeline_options = PdfPipelineOptions()
    pipeline_options.images_scale = IMAGE_RESOLUTION_SCALE
    pipeline_options.generate_picture_images = True

    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    start_time = time.time()

    conv_res = doc_converter.convert(input_doc_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    doc_filename = conv_res.input.file.stem

    # Save images of pictures and collect page numbers
    picture_counter = 0
    pictures_with_pages = []
    for element, _level in conv_res.document.iterate_items():
        if isinstance(element, PictureItem):
            picture_counter += 1
            element_image_filename = (
                output_dir / f"{doc_filename}-picture-{picture_counter}.png"
            )
            with element_image_filename.open("wb") as fp:
                element.get_image(conv_res.document).save(fp, "PNG")
            page_no = element.prov[0].page_no if element.prov else None
            pictures_with_pages.append((element, page_no, element_image_filename))

    # Save markdown with embedded pictures
    md_filename = output_dir / f"{doc_filename}-with-images.md"
    conv_res.document.save_as_markdown(md_filename, image_mode=ImageRefMode.EMBEDDED)

    # Read and modify markdown to include page numbers
    with open(md_filename, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Find all image placeholders
    image_pattern = r'!\[image\]\((data:image/[^)]+)\)'
    matches = re.findall(image_pattern, md_content)
    for i, match in enumerate(matches):
        if i < len(pictures_with_pages):
            _, page_no, _ = pictures_with_pages[i]
            if page_no is not None:
                new_alt = f"image from page {page_no}"
                md_content = md_content.replace(f'![image]({match})', f'![{new_alt}]({match})', 1)

    # Write modified markdown
    with open(md_filename, 'w', encoding='utf-8') as f:
        f.write(md_content)

    # Generate markdown with custom file references
    md_ref_filename = output_dir / f"{doc_filename}-with-image-refs-custom.md"
    markdown = conv_res.document.export_to_markdown()
    for i, (_, page_no, path) in enumerate(pictures_with_pages):
        if page_no is not None:
            new_alt = f"image from page {page_no}"
            markdown = markdown.replace(f"<!-- image -->", f"![{new_alt}]({path})", 1)
    with md_ref_filename.open("w", encoding="utf-8") as f:
        f.write(markdown)

    end_time = time.time() - start_time
    _log.info(f"Document converted and figures exported in {end_time:.2f} seconds.")

if __name__ == "__main__":
    main()