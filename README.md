# Advanced Resume Search Engine

A comprehensive resume search system that allows you to upload your own resume files (PDF, TXT, MD) and search through them using advanced AI embeddings.

## Features

### 🚀 **New Features**
- **Custom Resume Upload**: Upload your own PDF, TXT, or MD resume files
- **PDF Text Extraction**: Automatic conversion of PDF resumes to searchable text
- **Advanced Embedding Models**: Uses larger, more powerful embedding models (BAAI/bge-large-en-v1.5)
- **Drag & Drop Interface**: Easy file upload with drag and drop support
- **Real-time Indexing**: Create searchable indexes from your uploaded resumes
- **Dual Search Modes**: Switch between custom uploaded resumes and default Kaggle dataset

### 🔍 **Search Capabilities**
- Semantic search using state-of-the-art embedding models
- Support for complex job descriptions
- Similarity scoring and ranking
- Detailed resume previews
- Multiple file format support

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Start the application**:
```bash
python main.py
```

3. **Open your browser** and go to `http://localhost:8000`

## Usage

### Method 1: Upload Your Own Resumes (Recommended)

1. **Upload Files**:
   - Go to the "📁 Upload & Index" tab
   - Drag and drop your resume files (PDF, TXT, MD) or click to browse
   - Select your preferred embedding model (BAAI/bge-large-en-v1.5 recommended)
   - Click "🚀 Start Indexing"

2. **Search**:
   - Switch to the "🔍 Search Resumes" tab
   - Enter your job description
   - Click "Search Candidates"

### Method 2: Use Default Dataset

1. **Create default index** (optional):
```bash
python indexing.py
```

2. **Search** using the web interface

## Supported File Formats

- **PDF**: Automatic text extraction using pdfplumber and PyPDF2
- **TXT**: Plain text files
- **MD**: Markdown files

## Embedding Models

- **BAAI/bge-large-en-v1.5** (Recommended): Best quality, larger context window
- **BAAI/bge-base-en-v1.5**: Good balance of speed and quality
- **sentence-transformers/all-MiniLM-L6-v2**: Fastest, smaller model

## API Endpoints

### Core Endpoints
- `GET /`: Serve the web interface
- `POST /search`: Search resumes
- `GET /health`: Health check
- `GET /system-info`: Get system information

### Custom Indexing Endpoints
- `POST /upload-folder`: Upload resume files
- `POST /index-folder`: Index resumes from a folder
- `GET /person/{person_id}`: Get detailed person information

## File Structure

```
├── main.py                 # FastAPI application
├── custom_indexing.py      # Custom resume indexing system
├── custom_retrieval.py     # Custom resume search engine
├── indexing.py            # Original Kaggle dataset indexing
├── retrieval.py           # Original search engine
├── index.html             # Web interface
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## Technical Details

### Indexing Process
1. **File Processing**: Extract text from PDFs using multiple methods for accuracy
2. **Text Cleaning**: Process and clean extracted text
3. **Embedding Generation**: Create vector embeddings using sentence transformers
4. **Index Building**: Build FAISS index for fast similarity search
5. **Metadata Storage**: Save file information and embeddings

### Search Process
1. **Query Embedding**: Convert job description to vector
2. **Similarity Search**: Find most similar resume embeddings using FAISS
3. **Result Ranking**: Rank results by similarity score
4. **Data Retrieval**: Return detailed resume information

## Performance

- **Indexing Speed**: ~10-50 resumes per minute (depending on model and file size)
- **Search Speed**: Sub-second response times
- **Memory Usage**: ~100-500MB per 1000 resumes (depending on model)
- **Storage**: ~1-5MB per 100 resumes

## Troubleshooting

### Common Issues

1. **"No Index Loaded"**: Upload and index some resume files first
2. **PDF Extraction Fails**: Try converting PDF to TXT manually
3. **Memory Issues**: Use smaller embedding model or reduce batch size
4. **Slow Indexing**: Use faster embedding model or reduce file count

### Error Messages

- **"Folder not found"**: Check the folder path exists
- **"Unsupported file type"**: Only PDF, TXT, and MD files are supported
- **"Indexing failed"**: Check file permissions and disk space

## Development

### Adding New File Formats
1. Update `extract_text_from_file()` in `custom_indexing.py`
2. Add new file extension handling
3. Update the web interface file type validation

### Customizing Embedding Models
1. Modify `embedding_model_name` parameter in `CustomResumeIndexer`
2. Update the model selection in the web interface
3. Test with your specific use case

## License

This project is open source and available under the MIT License.
