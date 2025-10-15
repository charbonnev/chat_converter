#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Token Counter - Estimates token count for text files
Useful for determining how much conversation history fits in context windows
"""

import sys

def estimate_tokens(text):
    """
    Estimates token count using the ~4 characters per token rule
    This is approximate but works well for planning purposes
    """
    char_count = len(text)
    # Rule of thumb: ~4 characters = 1 token for English text
    estimated_tokens = char_count / 4
    return int(estimated_tokens)

def count_tokens_in_file(filename):
    """Read a file and estimate its token count"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tokens = estimate_tokens(content)
        chars = len(content)
        lines = content.count('\n') + 1
        words = len(content.split())
        
        print(f"\n📊 Token Estimate for: {filename}")
        print(f"{'='*50}")
        print(f"Characters:       {chars:,}")
        print(f"Words:            {words:,}")
        print(f"Lines:            {lines:,}")
        print(f"Estimated Tokens: {tokens:,}")
        print(f"{'='*50}")
        
        # Context window comparisons
        print(f"\n🎯 Context Window Fit:")
        print(f"  8k context:   {tokens / 8000 * 100:.1f}% full")
        print(f"  32k context:  {tokens / 32000 * 100:.1f}% full")
        print(f"  128k context: {tokens / 128000 * 100:.1f}% full")
        print(f"  256k context: {tokens / 256000 * 100:.1f}% full (Mini Maya!)")
        
        return tokens
        
    except FileNotFoundError:
        print(f"❌ Error: File '{filename}' not found")
        return None
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 count_tokens.py <filename>")
        print("Example: python3 count_tokens.py Mayasample.txt")
        sys.exit(1)
    
    filename = sys.argv[1]
    count_tokens_in_file(filename)
