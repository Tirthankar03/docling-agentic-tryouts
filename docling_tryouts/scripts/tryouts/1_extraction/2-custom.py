# custom pdf input to the base script

from docling.document_converter import DocumentConverter

converter = DocumentConverter()

# --------------------------------------------------------------
# Basic PDF extraction
# --------------------------------------------------------------

# result = converter.convert("./2024_sst_10.pdf")
result = converter.convert("./2024_sst_10_filtered.pdf")

document = result.document
markdown_output = document.export_to_markdown()
json_output = document.export_to_dict()

print(markdown_output)

print(json_output)
