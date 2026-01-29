# Contributing to StructBioReasoner Tutorial

Thank you for your interest in contributing! This document provides guidelines for contributing to the StructBioReasoner Tutorial repository.

## Ways to Contribute

### 1. Report Issues

- Use GitHub Issues to report bugs or suggest features
- Include detailed steps to reproduce any bugs
- Specify your environment (OS, Python version, LLM backend)

### 2. Improve Documentation

- Fix typos or clarify confusing sections
- Add examples or use cases
- Translate documentation

### 3. Add New Examples

- Propose new protein engineering examples
- Add support for additional LLM backends
- Create tutorials for specific applications

### 4. Fix Bugs

- Check open issues for bugs to fix
- Submit pull requests with fixes
- Include tests when possible

## Development Setup

```bash
# Clone the repository
git clone https://github.com/your-org/structbioreasoner-tutorial.git
cd structbioreasoner-tutorial

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest
```

## Pull Request Process

1. **Fork** the repository
2. **Create a branch** for your changes: `git checkout -b feature/my-feature`
3. **Make your changes** and commit with clear messages
4. **Test** your changes locally
5. **Push** to your fork: `git push origin feature/my-feature`
6. **Open a Pull Request** against the `main` branch

### PR Guidelines

- Keep changes focused and atomic
- Update documentation if needed
- Follow existing code style
- Add tests for new functionality
- Ensure all tests pass

## Code Style

- Use Python 3.8+ compatible syntax
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep lines under 100 characters

```python
def example_function(param1: str, param2: int = 10) -> Dict[str, Any]:
    """
    Brief description of the function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    """
    pass
```

## Adding a New LLM Backend

To add support for a new LLM provider:

1. Add a new client class in `scripts/llm_backends.py`:

```python
class NewProviderClient(BaseLLMClient):
    """Client for New Provider API."""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        # Initialize client
    
    def generate(self, prompt, system_prompt=None, temperature=None, max_tokens=None):
        # Implement generation
        pass
```

2. Register in `get_llm_client()` function

3. Add documentation in `docs/LLM_BACKEND_SETUP.md`

4. Test with existing examples

## Adding a New Example

New examples should:

1. Have both REAL and MOCK versions
2. Support multiple LLM backends
3. Include clear documentation in docstring
4. Follow the existing example structure
5. Be placed in `examples/` directory

## Questions?

- Open a GitHub Discussion for questions
- Contact maintainers at: your-email@anl.gov

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and contribute

Thank you for contributing! 🧬
