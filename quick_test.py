"""
Quick Ollama Test - Check if model is responding
"""
import ollama
import time

print("Testing Ollama connection...")
print("="*60)

# Test 1: Check models
print("\n1. Available models:")
try:
    models = ollama.list()
    print("✅ Ollama is running")
    print(f"   Models: {[m['name'] for m in models['models']]}")
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test 2: Simple chat with mistral
print("\n2. Testing mistral with simple prompt...")
start = time.time()

try:
    response = ollama.chat(
        model='mistral',
        messages=[{
            'role': 'user',
            'content': 'Say hello in one word'
        }]
    )
    
    elapsed = time.time() - start
    print(f"✅ Response received in {elapsed:.2f} seconds")
    print(f"   Response: {response['message']['content']}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test 3: Test with JSON format
print("\n3. Testing mistral with JSON format...")
start = time.time()

try:
    response = ollama.chat(
        model='mistral',
        messages=[{
            'role': 'user',
            'content': 'Return a JSON object with a single field "test" set to "success"'
        }],
        format='json'
    )
    
    elapsed = time.time() - start
    print(f"✅ JSON response received in {elapsed:.2f} seconds")
    print(f"   Response: {response['message']['content'][:100]}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

print("\n" + "="*60)
print("All tests passed! Mistral is working correctly.")
print("\nIf resume analysis is slow, try:")
print("1. Using phi3 instead: analyzer = ResumeAnalyzer(model='phi3:latest')")
print("2. Simplifying the prompt")
print("3. Checking system resources (RAM, CPU)")
