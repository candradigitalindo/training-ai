#!/usr/bin/env python3
"""
RAG (Retrieval Augmented Generation) System untuk AI Coding Assistant
Index codebase dan retrieve relevant context untuk model

Usage:
    # Index codebase
    python scripts/rag_system.py index --path=/path/to/projects
    
    # Query RAG
    python scripts/rag_system.py query --text="Repository Pattern examples"
    
    # Clear database
    python scripts/rag_system.py clear
"""
import os
import json
import fire
from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings


class RAGSystem:
    """RAG system untuk retrieve code dari codebase Anda"""
    
    def __init__(self, db_path: str = "./rag_database"):
        """
        Initialize RAG system
        
        Args:
            db_path: Path untuk ChromaDB storage
        """
        self.db_path = db_path
        
        # Initialize ChromaDB
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=db_path
        ))
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection("codebase")
        except:
            self.collection = self.client.create_collection(
                name="codebase",
                metadata={"description": "User codebase for RAG"}
            )
    
    def index_directory(
        self, 
        path: str,
        extensions: List[str] = None,
        exclude_dirs: List[str] = None
    ):
        """
        Index semua code files dalam directory
        
        Args:
            path: Root directory untuk index
            extensions: File extensions untuk index (default: common code files)
            exclude_dirs: Directories untuk skip
        """
        if extensions is None:
            extensions = [
                '.py', '.js', '.jsx', '.ts', '.tsx',
                '.php', '.go', '.dart', '.java',
                '.vue', '.html', '.css', '.scss',
                '.sql', '.sh', '.yaml', '.yml',
                '.json', '.md'
            ]
        
        if exclude_dirs is None:
            exclude_dirs = [
                'node_modules', 'vendor', '.git', 'dist',
                'build', '.dart_tool', '__pycache__',
                'venv', 'env', '.venv'
            ]
        
        print(f"🔍 Indexing codebase: {path}")
        print(f"📁 Extensions: {', '.join(extensions)}")
        print(f"🚫 Excluding: {', '.join(exclude_dirs)}")
        print("")
        
        indexed = 0
        skipped = 0
        
        for root, dirs, files in os.walk(path):
            # Filter directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                ext = os.path.splitext(file)[1]
                
                if ext not in extensions:
                    skipped += 1
                    continue
                
                try:
                    # Read file
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Skip empty or very small files
                    if len(content.strip()) < 50:
                        skipped += 1
                        continue
                    
                    # Determine language/framework
                    language = self._detect_language(file_path, content)
                    
                    # Create metadata
                    metadata = {
                        "path": file_path,
                        "filename": file,
                        "language": language,
                        "extension": ext,
                        "size": len(content)
                    }
                    
                    # Add to collection
                    doc_id = f"doc_{indexed}"
                    self.collection.add(
                        documents=[content],
                        metadatas=[metadata],
                        ids=[doc_id]
                    )
                    
                    indexed += 1
                    
                    if indexed % 10 == 0:
                        print(f"  Indexed: {indexed} files...")
                
                except Exception as e:
                    print(f"  ⚠️  Error indexing {file_path}: {e}")
                    skipped += 1
        
        print("")
        print("="*70)
        print("✅ Indexing Complete!")
        print("="*70)
        print(f"Indexed: {indexed} files")
        print(f"Skipped: {skipped} files")
        print(f"Database: {self.db_path}")
        print("="*70)
        
        return indexed
    
    def query(
        self, 
        text: str, 
        n_results: int = 5,
        language_filter: Optional[str] = None
    ) -> List[Dict]:
        """
        Query RAG database untuk relevant code
        
        Args:
            text: Query text
            n_results: Number of results
            language_filter: Filter by language (e.g., "Laravel", "React")
        
        Returns:
            List of relevant code snippets dengan metadata
        """
        where_filter = None
        if language_filter:
            where_filter = {"language": language_filter}
        
        results = self.collection.query(
            query_texts=[text],
            n_results=n_results,
            where=where_filter
        )
        
        # Format results
        formatted = []
        for i in range(len(results['documents'][0])):
            formatted.append({
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else None
            })
        
        return formatted
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        count = self.collection.count()
        
        # Get all metadata to analyze
        all_data = self.collection.get()
        
        languages = {}
        extensions = {}
        
        for metadata in all_data['metadatas']:
            lang = metadata.get('language', 'unknown')
            ext = metadata.get('extension', 'unknown')
            
            languages[lang] = languages.get(lang, 0) + 1
            extensions[ext] = extensions.get(ext, 0) + 1
        
        return {
            'total_documents': count,
            'languages': languages,
            'extensions': extensions
        }
    
    def clear(self):
        """Clear entire database"""
        self.client.delete_collection("codebase")
        self.collection = self.client.create_collection(
            name="codebase",
            metadata={"description": "User codebase for RAG"}
        )
        print("✅ Database cleared!")
    
    def _detect_language(self, file_path: str, content: str) -> str:
        """Detect programming language/framework"""
        path_lower = file_path.lower()
        content_lower = content.lower()
        
        # Laravel
        if 'laravel' in path_lower or 'artisan' in content_lower or 'illuminate\\' in content_lower:
            return "Laravel"
        
        # React
        if any(x in content for x in ['import React', 'from "react"', "from 'react'"]):
            return "React"
        
        # Vue
        if '.vue' in file_path or 'export default {' in content and '<template>' in content:
            return "Vue.js"
        
        # Flutter
        if 'flutter' in path_lower or 'import \'package:flutter' in content:
            return "Flutter"
        
        # Express.js
        if 'express' in content_lower and ('app.get' in content or 'app.post' in content):
            return "Express.js"
        
        # Go
        if file_path.endswith('.go'):
            if 'gin' in content_lower:
                return "Go (Gin)"
            elif 'fiber' in content_lower:
                return "Go (Fiber)"
            return "Go"
        
        # Generic by extension
        ext_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.jsx': 'React/JSX',
            '.tsx': 'React/TSX',
            '.php': 'PHP',
            '.dart': 'Dart',
            '.java': 'Java',
            '.sql': 'SQL',
            '.sh': 'Shell',
        }
        
        ext = os.path.splitext(file_path)[1]
        return ext_map.get(ext, 'Unknown')


def index(
    path: str,
    db_path: str = "./rag_database",
    extensions: str = None,
    exclude: str = None
):
    """
    Index codebase directory
    
    Args:
        path: Path to code directory
        db_path: Path untuk RAG database
        extensions: Comma-separated extensions (e.g., ".py,.js,.php")
        exclude: Comma-separated dirs to exclude (e.g., "node_modules,vendor")
    
    Example:
        python scripts/rag_system.py index --path=/path/to/projects
        python scripts/rag_system.py index --path=~/projects --extensions=".py,.js"
    """
    rag = RAGSystem(db_path=db_path)
    
    ext_list = extensions.split(',') if extensions else None
    exclude_list = exclude.split(',') if exclude else None
    
    rag.index_directory(
        path=os.path.expanduser(path),
        extensions=ext_list,
        exclude_dirs=exclude_list
    )


def query(
    text: str,
    n_results: int = 5,
    language: str = None,
    db_path: str = "./rag_database"
):
    """
    Query RAG database
    
    Args:
        text: Query text
        n_results: Number of results to return
        language: Filter by language (Laravel, React, etc.)
        db_path: Path to RAG database
    
    Example:
        python scripts/rag_system.py query --text="Repository Pattern examples"
        python scripts/rag_system.py query --text="React hooks" --language=React
    """
    rag = RAGSystem(db_path=db_path)
    
    results = rag.query(text, n_results=n_results, language_filter=language)
    
    print(f"🔍 Query: {text}")
    if language:
        print(f"🏷️  Filter: {language}")
    print(f"📊 Results: {len(results)}")
    print("")
    
    for i, result in enumerate(results, 1):
        print("="*70)
        print(f"Result #{i}")
        print("="*70)
        print(f"📁 File: {result['metadata']['filename']}")
        print(f"📂 Path: {result['metadata']['path']}")
        print(f"🏷️  Language: {result['metadata']['language']}")
        if result['distance']:
            print(f"📏 Distance: {result['distance']:.4f}")
        print("")
        print("Code Preview (first 500 chars):")
        print("-"*70)
        print(result['content'][:500])
        if len(result['content']) > 500:
            print("... (truncated)")
        print("")


def stats(db_path: str = "./rag_database"):
    """
    Show database statistics
    
    Example:
        python scripts/rag_system.py stats
    """
    rag = RAGSystem(db_path=db_path)
    stats = rag.get_stats()
    
    print("="*70)
    print("📊 RAG Database Statistics")
    print("="*70)
    print(f"Total Documents: {stats['total_documents']}")
    print("")
    print("Languages:")
    for lang, count in sorted(stats['languages'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {lang}: {count}")
    print("")
    print("Extensions:")
    for ext, count in sorted(stats['extensions'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {ext}: {count}")
    print("="*70)


def clear(db_path: str = "./rag_database"):
    """
    Clear entire RAG database
    
    Example:
        python scripts/rag_system.py clear
    """
    rag = RAGSystem(db_path=db_path)
    
    print("⚠️  This will delete all indexed code!")
    confirm = input("Are you sure? (yes/no): ")
    
    if confirm.lower() == 'yes':
        rag.clear()
    else:
        print("Cancelled.")


if __name__ == "__main__":
    fire.Fire({
        'index': index,
        'query': query,
        'stats': stats,
        'clear': clear
    })
