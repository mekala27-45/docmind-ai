# Python Programming Guide

## Introduction

Python is a high-level, interpreted programming language created by Guido van Rossum and first released in 1991. It emphasizes code readability with its notable use of significant indentation. Python supports multiple programming paradigms, including procedural, object-oriented, and functional programming.

## Key Features

Python's key features include dynamic typing, automatic memory management (garbage collection), and a comprehensive standard library. The language's simple syntax and readability make it ideal for beginners while remaining powerful enough for expert programmers.

## Data Types

Python has several built-in data types:

- **Integers** (int): Whole numbers like 42, -7, 0
- **Floats** (float): Decimal numbers like 3.14, -2.5
- **Strings** (str): Text sequences like "Hello, World!"
- **Booleans** (bool): True or False values
- **Lists** (list): Ordered, mutable collections [1, 2, 3]
- **Tuples** (tuple): Ordered, immutable collections (1, 2, 3)
- **Dictionaries** (dict): Key-value pairs {"name": "Alice", "age": 30}
- **Sets** (set): Unordered collections of unique elements {1, 2, 3}

## Functions

Functions in Python are defined using the `def` keyword. They can accept positional arguments, keyword arguments, default values, and variable-length arguments (*args, **kwargs). Python also supports lambda functions for short, anonymous functions.

Type hints were introduced in Python 3.5 and allow developers to annotate function parameters and return values. While not enforced at runtime, they improve code readability and enable static analysis tools like mypy.

## Object-Oriented Programming

Python supports OOP with classes and objects. Key concepts include encapsulation, inheritance, and polymorphism. Python uses special methods (dunder methods) like __init__, __str__, and __repr__ to customize class behavior.

Multiple inheritance is supported through the Method Resolution Order (MRO), which follows the C3 linearization algorithm. Abstract base classes (ABCs) from the abc module allow defining interfaces that subclasses must implement.

## Package Management

pip is the standard package manager for Python. The Python Package Index (PyPI) hosts over 400,000 packages. Virtual environments (venv, virtualenv) are used to isolate project dependencies. Modern tools like Poetry and PDM provide more comprehensive dependency management.

## Popular Libraries

- **NumPy**: Numerical computing with N-dimensional arrays
- **Pandas**: Data manipulation and analysis
- **Matplotlib/Plotly**: Data visualization
- **scikit-learn**: Machine learning algorithms
- **TensorFlow/PyTorch**: Deep learning frameworks
- **FastAPI/Flask/Django**: Web frameworks
- **SQLAlchemy**: Database ORM
- **Pydantic**: Data validation using Python type annotations

## Best Practices

Follow PEP 8 style guidelines for consistent code. Use virtual environments for every project. Write docstrings for all public functions and classes. Use type hints for better code documentation. Write unit tests using pytest or unittest. Use linters like ruff or flake8 to catch errors early.
