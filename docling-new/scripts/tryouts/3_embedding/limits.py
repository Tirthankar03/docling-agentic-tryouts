from typing import Dict, List, Tuple

import os
import lancedb
from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from dotenv import load_dotenv
from lancedb.pydantic import LanceModel, Vector
from lancedb.embeddings import EmbeddingFunction
import google.generativeai as genai

# from google.generativeai.embedding import e
from tiktoken import get_encoding
from transformers.tokenization_utils_base import PreTrainedTokenizerBase
from transformers import GPT2Tokenizer
from transformers import T5Tokenizer

# Load environment variables
load_dotenv()

# Configure Gemini API with API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


# Initialize tokenizer
# tokenizer = OpenAITokenizerWrapper()  # Load our custom tokenizer for OpenAI
# MAX_TOKENS = 2048  # text-embedding-3-large's maximum context length
# tokenizer = GPT2Tokenizer.from_pretrained("gpt2")
# MAX_TOKENS = 2048  # Set to your desired chunk size (e.g., for Gemini's embedding-001)
# tokenizer = T5Tokenizer.from_pretrained("t5-small")
# tokenizer.model_max_length = 2048  # Optional, as T5’s default is often higher
# MAX_TOKENS = 2048
tokenizer = T5Tokenizer.from_pretrained("t5-small")
tokenizer.model_max_length = 4096  # Allow larger initial sequences
MAX_TOKENS = 1536

# --------------------------------------------------------------
# Extract the data
# --------------------------------------------------------------

converter = DocumentConverter()
result = converter.convert("https://arxiv.org/pdf/2408.09869")

print("result>>", result)

# --------------------------------------------------------------
# Apply hybrid chunking
# --------------------------------------------------------------

chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=MAX_TOKENS,
    merge_peers=True,
)

chunk_iter = chunker.chunk(dl_doc=result.document)
chunks = list(chunk_iter)

for i, chunk in enumerate(chunks):
    token_count = len(tokenizer.encode(chunk.text))
    print(f"Chunk {i + 1}: {token_count} tokens")
    assert token_count <= MAX_TOKENS, f"Chunk {i + 1} exceeds MAX_TOKENS: {token_count}"

# # --------------------------------------------------------------
# # Define Gemini embedding function
# # --------------------------------------------------------------

class GeminiEmbeddingFunction(EmbeddingFunction):
    def compute_embeddings(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        for text in texts:
            response = genai.embed_content(model="models/embedding-001", content=text)
            embeddings.append(response['embedding'])
        return embeddings

    def ndims(self) -> int:
        return 768  # Dimension for embedding-001

gemini_func = GeminiEmbeddingFunction()

# def 

# # --------------------------------------------------------------
# # Testing Gemini's Token Limits with tiktoken Chunks
# # --------------------------------------------------------------


def test_gemini_token_limits(chunks: List, tokenizer: T5Tokenizer):
    print("Testing Gemini's token limits with tiktoken-generated chunks...")

    # Generate additional test chunks of varying sizes
    sample_text = " ".join(
        ["The quick brown fox jumps over the lazy dog"] * 1000
    )  # Long text
    test_sizes = [500, 1000, 1500, 2000, 2048, 2500, 3000]

    for size in test_sizes:
        # Tokenize and truncate to desired size
        tokens = tokenizer.encode(sample_text)[:size]
        print("tokens>>>", len(tokens))
        text = tokenizer.decode(tokens)
        print("text>>>", len(text))
        print("text>>>", text)

        tiktoken_count = len(tokens)

        try:
            # Attempt to embed with Gemini
            response = genai.embed_content(
                model="models/text-embedding-004", content=text
            )
            embedding = response["embedding"]
            print(
                f"tiktoken count: {tiktoken_count} tokens | Gemini accepted: Yes | Embedding length: {len(embedding)}"
            )
        except Exception as e:
            print(
                f"tiktoken count: {tiktoken_count} tokens | Gemini accepted: No | Error: {str(e)}"
            )

    # Test original chunks
    print("\nTesting original document chunks:")
    for i, chunk in enumerate(chunks[:5]):  # Limit to first 5 for brevity
        tiktoken_count = len(tokenizer.encode(chunk.text))
        try:
            response = genai.embed_content(
                model="models/text-embedding-004", content=chunk.text
            )
            print(response)
            embedding = response["embedding"]
            print(
                f"Chunk {i + 1} | tiktoken count: {tiktoken_count} tokens | Gemini accepted: Yes"
            )
        except Exception as e:
            print(
                f"Chunk {i + 1} | tiktoken count: {tiktoken_count} tokens | Gemini accepted: No | Error: {str(e)}"
            )


# # Run the test
test_gemini_token_limits(chunks, tokenizer)

# # --------------------------------------------------------------
# # Create and populate LanceDB table (optional, after testing)
# # --------------------------------------------------------------

# db = lancedb.connect("data/lancedb")

# class ChunkMetadata(LanceModel):
#     filename: str | None
#     page_numbers: List[int] | None
#     title: str | None

# class Chunks(LanceModel):
#     text: str = gemini_func.SourceField()
#     vector: Vector(gemini_func.ndims()) = gemini_func.VectorField()
#     metadata: ChunkMetadata

# table = db.create_table("docling", schema=Chunks, mode="overwrite")

# processed_chunks = [
#     {
#         "text": chunk.text,
#         "metadata": {
#             "filename": chunk.meta.origin.filename,
#             "page_numbers": [
#                 page_no for page_no in sorted(
#                     set(prov.page_no for item in chunk.meta.doc_items for prov in item.prov)
#                 )
#             ] or None,
#             "title": chunk.meta.headings[0] if chunk.meta.headings else None,
#         },
#     }
#     for chunk in chunks
# ]

# table.add(processed_chunks)
