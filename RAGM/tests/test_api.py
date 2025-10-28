"""Test script for ShellSage API"""
import requests
import json

API_URL = "http://localhost:8000/api/ask"

def test_query(query, platform_filter=None):
    """Send a test query to the API"""
    payload = {"query": query}
    if platform_filter:
        payload["platform_filter"] = platform_filter
    
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    if platform_filter:
        print(f"Platform Filter: {platform_filter}")
    print('='*60)
    
    try:
        response = requests.post(API_URL, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        print(f"\n📝 Answer:")
        print(result['answer'])
        
        print(f"\n📚 Source Commands ({len(result['source_commands'])}):")
        for i, cmd in enumerate(result['source_commands'][:3], 1):
            print(f"  {i}. {cmd['command']} ({cmd['platform']})")
            print(f"     {cmd['description'][:80]}...")
        
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    # Test 1: List files
    test_query("how do I list files in a directory?")
    
    # Test 2: Find files
    test_query("how to find a file by name?")
    
    # Test 3: Git commands
    test_query("how do I commit changes in git?")
    
    # Test 4: PowerShell specific
    test_query("how to get running processes?", platform_filter=["PowerShell"])
    
    print(f"\n{'='*60}")
    print("✅ Tests completed!")
    print('='*60)
