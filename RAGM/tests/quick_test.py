import requests
import json

response = requests.post(
    'http://localhost:8000/api/ask',
    json={'query': 'how do I list files sorted by size in Linux?'},
    timeout=30
)

result = response.json()
print("\n" + "="*70)
print("QUESTION:", result['question'])
print("="*70)
print("\nANSWER:")
print(result['answer'])
print("\n" + "="*70)
print(f"SOURCE COMMANDS ({len(result['source_commands'])}):")
print("="*70)
for i, cmd in enumerate(result['source_commands'][:5], 1):
    print(f"\n{i}. {cmd['command']} ({cmd['platform']})")
    print(f"   {cmd['description']}")
