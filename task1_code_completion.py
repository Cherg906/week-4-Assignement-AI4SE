"""
Task 1: AI-Powered Code Completion
Comparison of AI-suggested vs manual implementation for sorting dictionaries
"""

import time
import random
from typing import List, Dict, Any

# Sample data for testing
sample_data = [
    {"name": "Alice", "age": 30, "score": 85},
    {"name": "Bob", "age": 25, "score": 92},
    {"name": "Charlie", "age": 35, "score": 78},
    {"name": "Diana", "age": 28, "score": 88},
    {"name": "Eve", "age": 32, "score": 95}
]

# AI-Suggested Implementation (simulating GitHub Copilot/Tabnine style)
def sort_dictionaries_ai(data: List[Dict[str, Any]], key: str, reverse: bool = False) -> List[Dict[str, Any]]:
    """
    AI-suggested implementation using Python's built-in sorted() with lambda function.
    This is the typical approach suggested by AI code completion tools.
    
    Args:
        data: List of dictionaries to sort
        key: Dictionary key to sort by
        reverse: Sort in descending order if True
    
    Returns:
        Sorted list of dictionaries
    """
    try:
        return sorted(data, key=lambda x: x.get(key, float('-inf' if not reverse else float('inf'))), reverse=reverse)
    except (TypeError, AttributeError) as e:
        print(f"Error sorting by key '{key}': {e}")
        return data

# Manual Implementation
def sort_dictionaries_manual(data: List[Dict[str, Any]], key: str, reverse: bool = False) -> List[Dict[str, Any]]:
    """
    Manual implementation using bubble sort algorithm for educational purposes.
    This demonstrates a more explicit approach without relying on built-in functions.
    
    Args:
        data: List of dictionaries to sort
        key: Dictionary key to sort by
        reverse: Sort in descending order if True
    
    Returns:
        Sorted list of dictionaries
    """
    # Create a copy to avoid modifying original data
    sorted_data = data.copy()
    n = len(sorted_data)
    
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            try:
                val1 = sorted_data[j].get(key, 0)
                val2 = sorted_data[j + 1].get(key, 0)
                
                # Handle reverse sorting
                if reverse:
                    if val1 < val2:
                        sorted_data[j], sorted_data[j + 1] = sorted_data[j + 1], sorted_data[j]
                        swapped = True
                else:
                    if val1 > val2:
                        sorted_data[j], sorted_data[j + 1] = sorted_data[j + 1], sorted_data[j]
                        swapped = True
            except (TypeError, AttributeError):
                # Skip items with invalid comparison values
                continue
        
        if not swapped:
            break
    
    return sorted_data

# Performance Testing
def performance_test():
    """Compare performance between AI and manual implementations"""
    
    # Generate larger dataset for meaningful performance comparison
    large_dataset = [
        {"id": i, "value": random.randint(1, 1000), "name": f"Item_{i}"}
        for i in range(1000)
    ]
    
    print("=== Performance Comparison ===")
    
    # Test AI implementation
    start_time = time.time()
    result_ai = sort_dictionaries_ai(large_dataset, "value")
    ai_time = time.time() - start_time
    
    # Test manual implementation
    start_time = time.time()
    result_manual = sort_dictionaries_manual(large_dataset, "value")
    manual_time = time.time() - start_time
    
    print(f"AI Implementation Time: {ai_time:.6f} seconds")
    print(f"Manual Implementation Time: {manual_time:.6f} seconds")
    print(f"Performance Improvement: {manual_time / ai_time:.2f}x faster")
    
    # Verify both produce correct results
    ai_sorted = [item["value"] for item in result_ai[:10]]
    manual_sorted = [item["value"] for item in result_manual[:10]]
    
    print(f"\nFirst 10 values (AI): {ai_sorted}")
    print(f"First 10 values (Manual): {manual_sorted}")
    print(f"Results match: {ai_sorted == manual_sorted}")

# Demonstration
def demonstrate_sorting():
    """Demonstrate both implementations with sample data"""
    
    print("=== Sorting Demonstration ===")
    print("Original Data:")
    for item in sample_data:
        print(f"  {item}")
    
    print("\nAI Implementation - Sort by age:")
    ai_result = sort_dictionaries_ai(sample_data, "age")
    for item in ai_result:
        print(f"  {item}")
    
    print("\nManual Implementation - Sort by score (descending):")
    manual_result = sort_dictionaries_manual(sample_data, "score", reverse=True)
    for item in manual_result:
        print(f"  {item}")

if __name__ == "__main__":
    demonstrate_sorting()
    print("\n")
    performance_test()
