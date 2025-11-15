from fastapi import FastAPI, requests
from docling.document_converter import DocumentConverter
from openai import OpenAI
from utils.tokenizer import OpenAITokenizerWrapper
from dotenv import load_dotenv
from docling.chunking import HybridChunker


app = FastAPI()

load_dotenv()

client = OpenAI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/extract")
async def extract():


    # extraction
    converter = DocumentConverter()
    result = converter.convert("https://arxiv.org/pdf/2408.09869")

    # Test the URL accessibility first
    url = "https://cbseacademic.nic.in/web_material/CurriculumMain25/Sec/Social_Science_Sec_2024-25.pdf"
    response = requests.head(url, timeout=10)
    if response.status_code != 200:
        return {"error": f"URL not accessible, status code: {response.status_code}"}
    # result = converter.convert("https://cbseacademic.nic.in/web_material/CurriculumMain25/Sec/Social_Science_Sec_2024-25.pdf")


    
    
    print("result>>>>>", result) 
    
    document = result.document
    
    print("document>>>>>", document) 


    markdown_output = document.export_to_markdown()
    
    print("markdown_output>>>>>", markdown_output) 

    
    json_output = document.export_to_dict()
    

    print("json_output>>>>>", json_output) 


    return {"markdown_output": markdown_output}


@app.get("/chunk")
async def chunk():
    tokenizer = OpenAITokenizerWrapper()  # Load our custom tokenizer for OpenAI
    MAX_TOKENS = 8191  # text-embedding-3-large's maximum context length

    # --------------------------------------------------------------
    # Extract the data
    # --------------------------------------------------------------
    
    converter = DocumentConverter()
    result = converter.convert("https://arxiv.org/pdf/2408.09869")

    # --------------------------------------------------------------
    # Apply hybrid chunking
    # --------------------------------------------------------------

    chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=MAX_TOKENS,
    merge_peers=True,
    )

    chunk_iter = chunker.chunk(dl_doc=result.document)
    print("chunk_iter>>>>>", chunk_iter) 

    chunks = list(chunk_iter)
    print("chunks>>>>>", chunks) 


    len(chunks)

    print("chunkslen>>>>>", len(chunks)) 


    return {"chunks>>>>": chunks}
    