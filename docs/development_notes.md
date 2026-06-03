# Development Notes

This project was built step by step, and a few issues came up during development. I kept these notes to show the debugging process and the decisions made while building the platform.

## 1. API Authentication Issue

While testing the OpenRouteService API, the first request returned a `403` error.

The issue was caused by using the placeholder value instead of the real API key.

### What I learned

API keys must be added correctly in the request header. I also learned that API keys should never be exposed in public repositories, so the key was regenerated after testing.

---

## 2. Notebook Variable Errors

During dataset generation, I ran into errors such as:

```text
NameError: name 'requests' is not defined
NameError: name 'url' is not defined# Python
__pycache__/
*.pyc

# Jupyter
.ipynb_checkpoints/

# macOS
.DS_Store

# VS Code
.vscode/

# Environment
.env

# Temporary files
*.log

# Large screenshots
Screenshot*.png
Screenshot*.jpg
Screenshot*.jpeg