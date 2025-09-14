#!/usr/bin/env python3
"""
Test script for the Resume Search Engine
This script demonstrates how to use the search engine programmatically.
"""

import os
import sys
from retrieval import ResumeSearchEngine

def test_search_engine():
    """Test the search engine functionality."""
    print("🔍 Testing Resume Search Engine")
    print("=" * 50)
    
    # Check if required files exist
    if not os.path.exists("resume_index_all_info.faiss"):
        print("❌ Index file not found. Please run indexing.py first.")
        return False
    
    if not os.path.exists("resume_ids.json"):
        print("❌ Resume IDs file not found. Please run indexing.py first.")
        return False
    
    try:
        # Initialize search engine
        print("🚀 Initializing search engine...")
        search_engine = ResumeSearchEngine()
        print("✅ Search engine initialized successfully!")
        
        # Test job descriptions
        test_queries = [
            {
                "title": "Data Scientist",
                "description": "We are looking for a data scientist with experience in Python, machine learning, and large-scale data processing. The ideal candidate has 3+ years in industry experience."
            },
            {
                "title": "Software Engineer",
                "description": "Looking for a software engineer with expertise in web development, JavaScript, and cloud technologies. Full-stack development experience preferred."
            },
            {
                "title": "Machine Learning Engineer",
                "description": "Seeking a machine learning engineer with strong background in deep learning, neural networks, and AI model deployment."
            }
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n📋 Test Query {i}: {query['title']}")
            print("-" * 40)
            print(f"Description: {query['description']}")
            
            # Search for candidates
            results = search_engine.search_resumes(query['description'], top_k=3)
            
            if results:
                print(f"✅ Found {len(results)} matching candidates:")
                for j, result in enumerate(results, 1):
                    person = result['person_info']
                    score = result['similarity_score']
                    print(f"  {j}. {person['name']} (Match: {score:.1%})")
                    print(f"     Email: {person.get('email', 'N/A')}")
                    print(f"     Skills: {', '.join(result['skills'][:3])}...")
                    print()
            else:
                print("❌ No candidates found for this query.")
        
        print("🎉 All tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_search_engine()
    sys.exit(0 if success else 1) 