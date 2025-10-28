import json
import os
import re # Import the regular expressions library

# --- Configuration ---
input_file = '../database/processed/all_commands.json'
output_file = '../database/processed/all_commands_cleanerr.json'

# --- Expanded List of Invalid Words ---
# Added your suggestions and many other common non-command words.
INVALID_WORDS = {
    # Common English Stop Words
    'the', 'a', 'an', 'is', 'in', 'of', 'this', 'that', 'and', 'for', 'with',
    'are', 'was', 'were', 'it', 'as', 'by', 'on', 'or', 'to', 'if', 'be', 'i',
    'from', 'not', 'but', 'at', 'has', 'had', 'have', 'he', 'she', 'they',
    'you', 'we', 'so', 'can', 'do', 'will', 'its', 'all', 'any', 'use', 'using',
    'see', 'get', 'set', 'new', 'out', 'up', 'down', 'next', 'original',
    
    # Words from your request and similar ones
    'ensure', 'support', 'appreciate', 'command', 'commands', 'example', 'description',
    'platform', 'file', 'files', 'directory', 'output', 'input', 'value', 'string',
    'option', 'options', 'parameter', 'parameters', 'windows', 'linux', 'git',
    'powershell', 'bash', 'page', 'chapter', 'section', 'figure', 'table',

    # Add more as needed
    'name', 'local', 'display', 'writing', 'explain', 'how', 'script', 'session', 
    'functions', 'function', 'instructions', 'instruction', 'details', 'detail', 'base',
    'issues', 'issue', 'steps', 'step', 'information', 'info', 'data', 'example', 
    'what', 'why', 'when', 'where', 'who', 'which', 'would', 'could', 'should',
    'may', 'might', 'must', 'shall', 'immediately', 'returned', 'inculding', 'includes',
    'include', 'including', 'such', 'various', 'different', 'related', 'specific',
    'variety', 'particular', 'varied', 'diverse', 'numerous', 'multiple', 'several',
    'varied', 'assorted', 'miscellaneous', 'sundry', 'divergent', 'heterogeneous',
    'change', 'changed', 'changing', 'changes', 'statement', 'statements', 'even',
    'still', 'just', 'also', 'really', 'very', 'quite', 'rather', 'somewhat', 'fairly', 'extremely',
    'during', 'before', 'after', 'above', 'below', 'over', 'under', 'between',
    'among', 'within', 'without', 'along', 'across', 'through', 'generated', 'generate',
    'editor', 'environment', 'only', 'your', 'team', 'things', 'ours', 'our',
    'theirs', 'thee', 'thou', 'ye', 'hath', 'dost', 'doth', 'art', 'wert',
    'topic.' 'topic', 'several', 'various', 'misc', 'misc.', 'etc', 'etc.', 'and/or', 'following', 
    'validate', 'valid', 'invalid', 'check', 'checking', 'checked', 'ensure', 'ensuring',
    'more', 'issues', 'project', 'projects', 'task', 'tasks', 'work', 'working', 'worked', 'synopsis',
    'then', 'section', 'severals', 'concepts', 'ideas', 'idea', 'overview', 'summarize', 'summarizes', 'summarized',
    'introduction', 'introduce', 'introduces', 'introduced', 'displayed', 'shown', 'show', 'shows', 'showing',
    'may', 'might', 'perhaps', 'possibly', 'likely', 'unlikely', 'certainly', 'definitely', 'primary',
    'obvious', 'following', 'preceding', 'subsequent', 'latter', 'former', 'first', 'second', 'one','name.',
    'computer', 'computer.'
}

print(f"Reading from: {input_file}")
try:
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"❌ ERROR: File not found at {input_file}. Make sure the path is correct.")
    exit()

original_count = len(data)
cleaned_data = []
removed_count = 0

print("🧹 Starting the enhanced cleaning process...")

# --- Main Cleaning Loop ---
for entry in data:
    command_text = entry.get('command', '').strip()
    
    # Get the first "word" for rule checking
    first_word = command_text.lower().split(' ')[0]

    # --- Filtering Rules ---
    # Rule 1: Skip if the command text is empty or is an invalid word.
    if not first_word or first_word in INVALID_WORDS:
        removed_count += 1
        continue

    # Rule 2: Skip if the command is too short (likely not a real command).
    if len(first_word) < 2:
        removed_count += 1
        continue
    
    # Rule 3: Skip if the command is just a number or a version number (e.g., "2.0").
    if first_word.isnumeric() or ('.' in first_word and first_word.replace('.', '').isnumeric()):
        removed_count += 1
        continue
        
    # Rule 4 (NEW): Skip if the command contains no letters (e.g., "---", "###", "123-456").
    if not re.search('[a-zA-Z]', command_text):
        removed_count += 1
        continue
        
    # Rule 5 (NEW): Skip if the command is excessively long, which often indicates a parsing error.
    if len(command_text) > 150:
        removed_count += 1
        continue

    # If the entry passes all the rules, we keep it.
    cleaned_data.append(entry)

print("💾 Writing cleaned data to new file...")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(cleaned_data, f, indent=4)

print("\n--- ✅ Cleaning Complete! ---")
print(f"Original number of commands: {original_count}")
print(f"Number of valid commands found: {len(cleaned_data)}")
print(f"Number of invalid commands removed: {removed_count}")
print(f"Your clean data is now available at: {output_file}")