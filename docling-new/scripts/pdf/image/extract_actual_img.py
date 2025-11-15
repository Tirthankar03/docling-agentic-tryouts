from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling_core.types.doc import PictureItem, TextItem

from sentence_transformers import SentenceTransformer, util
from PIL import Image
import io


def extract_images_and_text_with_embeddings(pdf_path, query_text):
    # Setup embedding model
    model = SentenceTransformer("all-MiniLM-L6-v2")  # Lightweight + fast

    # Step 1: Extract using Docling
    opts = PdfPipelineOptions(generate_picture_images=True, images_scale=2.0)
    conv = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
    )
    res = conv.convert(pdf_path)
    doc = res.document

    image_blocks = []
    text_blocks = []

    # Step 2: Iterate over items
    for element, _ in doc.iterate_items():
        if isinstance(element, TextItem):
            prov = element.prov[0]
            text_blocks.append(
                {"page": prov.page_no, "bbox": prov.bbox, "text": element.text.strip()}
            )
        elif isinstance(element, PictureItem):
            prov = element.prov[0]
            img = element.get_image(doc)
            if img:
                image_blocks.append(
                    {"page": prov.page_no, "bbox": prov.bbox, "image": img}
                )

    # Step 3: Match each image to its nearest text
    matches = []
    for img_block in image_blocks:
        img_page = img_block["page"]
        img_bbox = img_block["bbox"]
        nearby_texts = []

        for t in text_blocks:
            if t["page"] != img_page:
                continue
            # Check vertical overlap or bounding box closeness
            dist = abs((img_bbox.b + img_bbox.t) / 2 - (t["bbox"].b + t["bbox"].t) / 2)
            if dist < 150:  # tune threshold
                nearby_texts.append(t["text"])

        if nearby_texts:
            caption = " ".join(nearby_texts)
        else:
            caption = "image on page " + str(img_page)

        matches.append(
            {"image": img_block["image"], "caption": caption, "page": img_page}
        )

    # Step 4: Compare query with captions
    captions = [m["caption"] for m in matches]
    caption_embeddings = model.encode(captions, convert_to_tensor=True)
    query_embedding = model.encode(query_text, convert_to_tensor=True)

    scores = util.cos_sim(query_embedding, caption_embeddings)[0]
    best_idx = scores.argmax().item()
    best_match = matches[best_idx]

    # Step 5: Save or return the best image
    best_img = best_match["image"]
    out_path = f"best_match_page_{best_match['page']}.png"
    best_img.save(out_path)

    print(f"✅ Best match saved: {out_path}")
    print(f"📄 Page: {best_match['page']}")
    print(f"📝 Caption: {best_match['caption']}")
    print(f"📈 Similarity Score: {scores[best_idx]:.3f}")

    return out_path


# Example usage
if __name__ == "__main__":
    extract_images_and_text_with_embeddings(
        "/home/aun1x/freelance_AI/docling-new/pyq/class 10/science/filtered/2025 31-3-1 Set 1_2025.pdf",
        """As shown in the diagram, an electric circuit consisting of an ammeter, a
voltmeter, 4 cells of 1∙5 V each, a plug key with a gap XY was set up.
Voltmeter and ammeter readings were recorded in the observation table
for four arrangements as given below :
Arrangement No. 1 – only resistor R1 in gap XY
Arrangement No. 2 – only resistor R2 in gap XY
Arrangement No. 3 – Resistors R1 and R2 in series in gap XY
Arrangement No. 4 – Resistors R1 and R2 in parallel in gap XY""",
    )
