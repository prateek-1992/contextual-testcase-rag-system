from fastapi import FastAPI

from routes import generate, ingest, search
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


app = FastAPI(
    title="QA Test Case Generator API",
    description="Generate test cases using RAG and LLMs",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#include routers
app.include_router(search.router, prefix="/api", tags=["Search"])
app.include_router(ingest.router, prefix="/api", tags=["Ingest"])
app.include_router(generate.router, prefix="/api", tags=["Generate"])



@app.get("/")
def root():
    return {"message": "Hello, World!"}



@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    import multiprocessing
    # Fix for macOS multiprocessing spawn issues with uvicorn reload
    if hasattr(multiprocessing, 'set_start_method'):
        try:
            multiprocessing.set_start_method('spawn', force=True)
        except RuntimeError:
            pass  # Already set
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, reload_dirs=["."])