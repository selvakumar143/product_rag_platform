import os


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-jwt')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL',
                                        'sqlite:///product_rag.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    OPENSEARCH_URL = os.getenv('OPENSEARCH_URL', 'http://localhost:9200')
    OPENSEARCH_USERNAME = os.getenv('OPENSEARCH_USERNAME', '')
    OPENSEARCH_PASSWORD = os.getenv('OPENSEARCH_PASSWORD', '')
    OPENSEARCH_INDEX = os.getenv('OPENSEARCH_INDEX', 'products')
    VECTOR_DIMENSION = int(os.getenv('VECTOR_DIMENSION', '384'))
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL',
                                'sentence-transformers/all-MiniLM-L6-v2')
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'ollama')
    OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')
    CORS_ORIGINS = [
        x.strip()
        for x in os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',')
        if x.strip()
    ]
