# 🚀 Menggunakan Model untuk Coding - Complete Guide

Setelah training selesai, model AI Anda bisa digunakan untuk coding dengan berbagai cara!

## ✅ Model Siap Pakai

Setelah training, Anda punya:
```
checkpoints/run1/
├── adapter_config.json      # LoRA adapter config
├── adapter_model.bin         # LoRA weights (~500MB - 2GB)
├── config.json               # Model config
├── tokenizer_config.json     # Tokenizer config
├── special_tokens_map.json   # Special tokens
└── trainer_state.json        # Training state
```

**Total size:** ~500MB - 2GB (hanya LoRA adapter, bukan full model!)

## 🎯 5 Cara Menggunakan Model

### 1. Command Line Interface (CLI) ⭐ Paling Mudah

```bash
# Test langsung dari terminal
python scripts/inference.py \
  --model_path=./checkpoints/run1 \
  --prompt="Buatkan fungsi Python untuk binary search"

# Output:
"""
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    
    while left <= right:
        mid = (left + right) // 2
        
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1
"""
```

**Interactive mode:**
```bash
python scripts/inference.py --model_path=./checkpoints/run1 --interactive

# >>> Buatkan class React button component
# >>> Fix bug pada code berikut: [paste code]
# >>> Explain fungsi ini: [paste code]
```

### 2. API Server ⭐⭐⭐⭐⭐ Production Ready

**Start server:**
```bash
# Start API server
python scripts/run_server.py \
  --model_path=./checkpoints/run1 \
  --port=8000

# Server running at: http://localhost:8000
```

**Usage dari code:**
```python
import requests

# Generate code
response = requests.post('http://localhost:8000/generate', json={
    'prompt': 'Buatkan fungsi quicksort',
    'max_length': 512,
    'temperature': 0.7
})

code = response.json()['generated_text']
print(code)
```

**Usage dari terminal:**
```bash
# Generate code
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Buatkan REST API dengan Express.js",
    "max_length": 1024
  }'

# Code review
curl -X POST http://localhost:8000/code-review \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def add(a, b): return a + b"
  }'

# Explain code
curl -X POST http://localhost:8000/explain-code \
  -H "Content-Type: application/json" \
  -d '{
    "code": "const factorial = n => n <= 1 ? 1 : n * factorial(n-1)"
  }'
```

### 3. Python Library Integration

```python
from src.models.model import CodingAssistantModel

# Load model (sekali saja)
model = CodingAssistantModel.from_pretrained(
    "./checkpoints/run1",
    device="cuda"  # atau "cpu"
)

# Generate code
result = model.generate(
    prompt="Buatkan fungsi untuk merge sort",
    max_length=512,
    temperature=0.7,
    top_p=0.95
)

print(result)

# Batch generation
prompts = [
    "Buatkan class Python untuk LinkedList",
    "Implementasi binary tree traversal",
    "React component untuk login form"
]

results = model.batch_generate(prompts, max_length=1024)
for prompt, code in zip(prompts, results):
    print(f"\n### {prompt}\n{code}\n")
```

### 4. VS Code Extension Integration 🎨

Buat extension sederhana untuk VS Code:

**Setup:**
```bash
# Install VS Code extension development tools
npm install -g yo generator-code

# Generate extension
yo code
# Pilih: New Extension (TypeScript)
# Name: deepseek-assistant
```

**Extension code (extension.ts):**
```typescript
import * as vscode from 'vscode';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export function activate(context: vscode.ExtensionContext) {
    
    // Command: Generate code from comment
    let generateCommand = vscode.commands.registerCommand(
        'deepseek-assistant.generate',
        async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) return;

            const selection = editor.selection;
            const prompt = editor.document.getText(selection);

            if (!prompt) {
                vscode.window.showErrorMessage('Select a comment or prompt');
                return;
            }

            try {
                const response = await axios.post(`${API_URL}/generate`, {
                    prompt: prompt,
                    max_length: 512
                });

                const code = response.data.generated_text;
                
                editor.edit(editBuilder => {
                    editBuilder.replace(selection, code);
                });
            } catch (error) {
                vscode.window.showErrorMessage('Failed to generate code');
            }
        }
    );

    // Command: Code review
    let reviewCommand = vscode.commands.registerCommand(
        'deepseek-assistant.review',
        async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) return;

            const code = editor.document.getText();

            try {
                const response = await axios.post(`${API_URL}/code-review`, {
                    code: code
                });

                const review = response.data.review;
                
                vscode.window.showInformationMessage(
                    review,
                    { modal: true }
                );
            } catch (error) {
                vscode.window.showErrorMessage('Failed to review code');
            }
        }
    );

    context.subscriptions.push(generateCommand, reviewCommand);
}
```

**Keybindings (package.json):**
```json
{
  "contributes": {
    "commands": [
      {
        "command": "deepseek-assistant.generate",
        "title": "DeepSeek: Generate Code"
      },
      {
        "command": "deepseek-assistant.review",
        "title": "DeepSeek: Review Code"
      }
    ],
    "keybindings": [
      {
        "command": "deepseek-assistant.generate",
        "key": "ctrl+shift+g",
        "mac": "cmd+shift+g"
      }
    ]
  }
}
```

**Usage:**
1. Select comment: `// Buatkan fungsi untuk sorting`
2. Press `Cmd+Shift+G` (Mac) atau `Ctrl+Shift+G` (Windows/Linux)
3. Code auto-generated! ✨

### 5. Jupyter Notebook Integration

```python
# notebook_helper.py
from src.models.model import CodingAssistantModel

class CodeAssistant:
    def __init__(self, model_path="./checkpoints/run1"):
        print("Loading model...")
        self.model = CodingAssistantModel.from_pretrained(model_path)
        print("✅ Model ready!")
    
    def generate(self, prompt, max_length=512):
        """Generate code from prompt"""
        code = self.model.generate(
            prompt=prompt,
            max_length=max_length,
            temperature=0.7
        )
        return code
    
    def review(self, code):
        """Review code"""
        prompt = f"Review this code and suggest improvements:\n\n{code}"
        return self.model.generate(prompt, max_length=1024)
    
    def explain(self, code):
        """Explain code"""
        prompt = f"Explain this code:\n\n{code}"
        return self.model.generate(prompt, max_length=512)

# In Jupyter notebook:
from notebook_helper import CodeAssistant

assistant = CodeAssistant()

# Generate
code = assistant.generate("Buatkan class untuk Queue")
print(code)

# Review
review = assistant.review("""
def add(a, b):
    return a + b
""")
print(review)
```

## 🎯 Real-World Use Cases

### Use Case 1: Code Generation

```bash
# Terminal
python scripts/inference.py \
  --model_path=./checkpoints/run1 \
  --prompt="Buatkan REST API untuk user authentication dengan JWT"
```

**Output:**
```javascript
const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');

const router = express.Router();
const JWT_SECRET = process.env.JWT_SECRET;

router.post('/login', async (req, res) => {
    const { email, password } = req.body;
    
    try {
        const user = await User.findOne({ email });
        if (!user) {
            return res.status(401).json({ error: 'Invalid credentials' });
        }
        
        const isValid = await bcrypt.compare(password, user.password);
        if (!isValid) {
            return res.status(401).json({ error: 'Invalid credentials' });
        }
        
        const token = jwt.sign({ userId: user.id }, JWT_SECRET, {
            expiresIn: '24h'
        });
        
        res.json({ token, user: { id: user.id, email: user.email } });
    } catch (error) {
        res.status(500).json({ error: 'Server error' });
    }
});

module.exports = router;
```

### Use Case 2: Code Review

```python
import requests

code_to_review = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)
"""

response = requests.post('http://localhost:8000/code-review', json={
    'code': code_to_review
})

print(response.json()['review'])
```

**Output:**
```
Code Review:

Issues:
1. ❌ No handling for empty list (will raise ZeroDivisionError)
2. ⚠️ No type hints
3. ⚠️ No docstring

Suggestions:
1. Add empty list check
2. Add type hints for better code clarity
3. Add docstring
4. Could use built-in sum() function

Improved version:

def calculate_average(numbers: list[float]) -> float:
    """
    Calculate average of a list of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        Average value
        
    Raises:
        ValueError: If list is empty
    """
    if not numbers:
        raise ValueError("Cannot calculate average of empty list")
    
    return sum(numbers) / len(numbers)
```

### Use Case 3: Code Explanation

```bash
curl -X POST http://localhost:8000/explain-code \
  -H "Content-Type: application/json" \
  -d '{
    "code": "const memoize = fn => { const cache = {}; return (...args) => { const key = JSON.stringify(args); return cache[key] || (cache[key] = fn(...args)); }; };"
  }'
```

**Output:**
```
Penjelasan Code:

Ini adalah implementasi memoization pattern dalam JavaScript.

Fungsi `memoize` menerima fungsi `fn` sebagai parameter dan mengembalikan
versi yang di-memoize (cached).

Cara kerja:
1. Membuat object `cache` untuk menyimpan hasil perhitungan
2. Mengembalikan fungsi baru yang:
   - Menerima arguments apapun (...args)
   - Convert arguments ke string sebagai cache key
   - Cek apakah hasil sudah ada di cache
   - Jika ada: return dari cache
   - Jika tidak: execute fn(...args) dan simpan di cache

Kegunaan:
- Optimasi performa untuk fungsi yang sering dipanggil dengan input sama
- Cocok untuk recursive functions (fibonacci, factorial)

Contoh penggunaan:
const fibonacci = memoize(n => n <= 1 ? n : fibonacci(n-1) + fibonacci(n-2));
```

## 🚀 Deploy Model ke Production

### Option 1: Docker Container

```dockerfile
# Dockerfile
FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04

RUN apt-get update && apt-get install -y python3 python3-pip
COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY . /app
WORKDIR /app

CMD ["python3", "scripts/run_server.py", "--model_path=./checkpoints/run1", "--host=0.0.0.0"]
```

```bash
# Build & run
docker build -t coding-assistant .
docker run -p 8000:8000 --gpus all coding-assistant
```

### Option 2: Cloud Deployment (Modal.com)

```python
# deploy_modal.py
import modal

stub = modal.Stub("coding-assistant")

@stub.function(
    gpu="A10G",
    image=modal.Image.debian_slim().pip_install_from_requirements("requirements.txt")
)
@modal.web_endpoint()
def generate_code(prompt: str):
    from src.models.model import CodingAssistantModel
    
    model = CodingAssistantModel.from_pretrained("./checkpoints/run1")
    code = model.generate(prompt, max_length=512)
    
    return {"code": code}
```

```bash
# Deploy
modal deploy deploy_modal.py

# Access
curl https://your-app.modal.run/generate_code?prompt="Buatkan+fungsi+quicksort"
```

### Option 3: HuggingFace Spaces

```bash
# Upload model ke HuggingFace
python scripts/backup_to_hf.py backup \
  --checkpoint_dir=./checkpoints/run1 \
  --repo_name=deepseek-coder-finetuned

# Create Gradio app
# app.py
import gradio as gr
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

model_name = "deepseek-ai/deepseek-coder-33b-instruct"
adapter_name = "your-username/deepseek-coder-finetuned"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, load_in_4bit=True)
model = PeftModel.from_pretrained(model, adapter_name)

def generate_code(prompt):
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=512)
    return tokenizer.decode(outputs[0])

demo = gr.Interface(
    fn=generate_code,
    inputs="text",
    outputs="text",
    title="DeepSeek Coding Assistant"
)

demo.launch()
```

## 📊 Performance Comparison

**vs GitHub Copilot:**

| Feature | Copilot | Your Model | Winner |
|---------|---------|------------|--------|
| Latency | ~500ms | 100-300ms (local) | ⭐ Your Model |
| Privacy | ❌ Cloud | ✅ 100% local | ⭐ Your Model |
| Custom trained | ❌ No | ✅ Yes | ⭐ Your Model |
| Cost | $10/mo | Free (after training) | ⭐ Your Model |
| Quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ (depends on data) | Copilot |
| IDE Integration | ✅ Native | ⚠️ DIY | Copilot |
| Multi-language | ✅ Excellent | ⭐⭐⭐⭐ (depends on data) | Copilot |

## 🎯 Best Practices

### 1. Model Loading (Cache)

```python
# Singleton pattern untuk avoid reload
class ModelSingleton:
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_model(self, model_path="./checkpoints/run1"):
        if self._model is None:
            self._model = CodingAssistantModel.from_pretrained(model_path)
        return self._model

# Usage
model = ModelSingleton().get_model()
```

### 2. Prompt Engineering

```python
# Good prompts
good_prompts = [
    "Buatkan fungsi Python untuk binary search",
    "Implementasi REST API untuk user authentication",
    "React component untuk data table dengan pagination"
]

# Bad prompts
bad_prompts = [
    "buat fungsi",  # Too vague
    "code",  # No context
    "help"  # Not specific
]

# Best practice: Be specific
prompt = """
Task: Create a Python function
Name: merge_sorted_lists
Input: Two sorted lists
Output: One merged sorted list
Constraints: O(n+m) time complexity
"""
```

### 3. Temperature Tuning

```python
# Code generation (deterministic)
code = model.generate(prompt, temperature=0.2, top_p=0.9)

# Creative solutions (exploration)
code = model.generate(prompt, temperature=0.8, top_p=0.95)

# Code review/explanation (balanced)
review = model.generate(prompt, temperature=0.5, top_p=0.92)
```

## ✅ Checklist Menggunakan Model

- [ ] Model sudah di-train dan checkpoint tersimpan
- [ ] Test inference dengan `scripts/inference.py`
- [ ] Start API server untuk production use
- [ ] (Optional) Buat VS Code extension
- [ ] (Optional) Deploy ke cloud
- [ ] Monitor performa dan quality
- [ ] Iterate: retrain dengan feedback

---

**Kesimpulan:** Model LANGSUNG bisa digunakan untuk coding setelah training! Tinggal pilih mau pakai CLI, API, atau integration ke IDE. 🚀
