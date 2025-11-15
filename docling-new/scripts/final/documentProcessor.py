
from typing import List, Iterator
import os
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker, BaseChunk
from docling.document_converter import DocumentConverter, ConversionResult
from docling.datamodel.document import DoclingDocument
from dotenv import load_dotenv
import google.generativeai as genai
from transformers import T5Tokenizer, PreTrainedTokenizerBase

class DocumentProcessor:
    # Class-level constants (public)
    MAX_TOKENS: int = 1536
    
    def __init__(self):
        """Initialize the DocumentProcessor with necessary configurations"""
        # Private attributes with proper type hints
        self._tokenizer: PreTrainedTokenizerBase = None  # type: ignore
        self._converter: DocumentConverter = None  # type: ignore
        self._chunker: HybridChunker = None  # type: ignore
        
        # Call setup methods
        self._setup_environment()
        self._setup_tokenizer()
        self._setup_converter()
        self._setup_chunker()

    # Private method
    def _setup_environment(self) -> None:
        """Load environment variables and configure Gemini API"""
        load_dotenv()
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    # Private method
    def _setup_tokenizer(self) -> None:
        """Initialize the T5 tokenizer"""
        self._tokenizer = T5Tokenizer.from_pretrained("t5-small")
        self._tokenizer.model_max_length = 4096  # Allow larger initial sequences

    # Private method
    def _setup_converter(self) -> None:
        """Initialize the document converter"""
        self._converter = DocumentConverter()

    # Private method
    def _setup_chunker(self) -> None:
        """Initialize the hybrid chunker"""
        self._chunker = HybridChunker(
            tokenizer=self._tokenizer,
            max_tokens=self.MAX_TOKENS,
            merge_peers=True,
        )

    # Public method
    def convert_document(self, url: str) -> ConversionResult:
        """Convert a document from a given URL"""
        return self._converter.convert(url)

    # Public method
    def process_chunks(self, document: DoclingDocument) -> List[BaseChunk]:
        """Process document into chunks and return them"""
        chunk_iter: Iterator[BaseChunk] = self._chunker.chunk(dl_doc=document)
        return list(chunk_iter)

    # Public method
    def analyze_chunks(self, chunks: List[BaseChunk]) -> None:
        """Analyze and print chunk information"""
        for i, chunk in enumerate(chunks):
            #####
            print("chunk______>", chunk.model_dump)
            #####
            token_count: int = len(self._tokenizer.encode(chunk.text))
            print(f"Chunk {i + 1}: {token_count} tokens")
            assert token_count <= self.MAX_TOKENS, f"Chunk {i + 1} exceeds MAX_TOKENS: {token_count}"

    # Public method (main entry point)
    def process(self, url: str) -> None:
        """Process a document from URL through conversion and chunking"""
        # Convert document
        result: ConversionResult = self.convert_document(url)
        # print("result>>", result)
        
        # Process chunks
        chunks: List[BaseChunk] = self.process_chunks(result.document)
        
        # print("chunk______model_dump>", chunks[0].model_dump())
        # print("chunk______model_dump_json>", chunks[0].model_dump_json())

        # Analyze chunks
        self.analyze_chunks(chunks)


# Usage example
if __name__ == "__main__":
    processor = DocumentProcessor()
    # processor.process("https://arxiv.org/pdf/2408.09869")
    processor.process("/home/aun1x/freelance_AI/docling-new/scripts/pdf/avix_filtered.pdf")
    