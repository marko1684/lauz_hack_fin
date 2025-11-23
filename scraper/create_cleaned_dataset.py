#!/usr/bin/env python3
"""
Create a cleaned dataset by applying junk removal to all patent text.
This will be used to regenerate embeddings with clean text.
"""
import json
import re
import sys
from pathlib import Path

def remove_junk(text):
    """Remove FIG references, bracketed numbers, and parenthetical references."""
    if not text:
        return text
    
    cleaned_text = text

    # Remove FIG. X, Figure X, etc.
    cleaned_text = re.sub(
        r'\b(?:fig|figure|img|image|FIG|FIGURE|IMG|IMAGE|Figs|FIGS)\.?\s*\d+\b',
        '', cleaned_text,
        flags=re.IGNORECASE
    )

    # Remove bracketed numbers like [1], [23], etc.
    cleaned_text = re.sub(r'\[\s*\d+\s*\]', '', cleaned_text)
    
    # Remove parenthetical references like (see Fig. 3), (1), (a), (i)
    cleaned_text = re.sub(r'\(\s*(?:\d+|[ivx]+|[a-zA-Z])\s*\)', '', cleaned_text, flags=re.IGNORECASE)
    
    # Clean up extra whitespace
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    cleaned_text = re.sub(r'\n\s*\n', '\n\n', cleaned_text)
    cleaned_text = cleaned_text.strip()

    return cleaned_text

def clean_patent_data(patents):
    """Apply junk removal to all patent sections."""
    cleaned_patents = []
    
    for i, patent in enumerate(patents):
        if i % 100 == 0:
            print(f"Processing patent {i+1}/{len(patents)}...")
        
        cleaned = patent.copy()
        
        # Clean each section
        if cleaned.get('abstract'):
            cleaned['abstract'] = remove_junk(cleaned['abstract'])
        
        if cleaned.get('description'):
            cleaned['description'] = remove_junk(cleaned['description'])
        
        if cleaned.get('claims'):
            cleaned['claims'] = remove_junk(cleaned['claims'])
        
        cleaned_patents.append(cleaned)
    
    return cleaned_patents

def main():
    # Paths
    input_file = Path('normalized_out2.json')
    output_file = Path('normalize_full_cleaned.json')
    
    if not input_file.exists():
        print(f"Error: {input_file} not found!")
        print("Make sure you have normalized_out2.json in the scraper directory")
        sys.exit(1)
    
    print(f"Loading patents from {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        patents = json.load(f)
    
    print(f"Loaded {len(patents)} patents")
    print("\nApplying junk removal to all patent text...")
    
    cleaned_patents = clean_patent_data(patents)
    
    print(f"\nSaving cleaned patents to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_patents, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Successfully created {output_file}")
    print(f"  Total patents: {len(cleaned_patents)}")
    
    # Show example of cleaning effect
    print("\n" + "="*60)
    print("EXAMPLE OF CLEANING EFFECT:")
    print("="*60)
    
    # Find a patent with description
    for orig, clean in zip(patents[:5], cleaned_patents[:5]):
        if orig.get('description') and len(orig['description']) > 200:
            orig_desc = orig['description'][:300]
            clean_desc = clean['description'][:300]
            
            if orig_desc != clean_desc:
                print(f"\nPatent: {orig.get('title', 'Unknown')}")
                print(f"\nORIGINAL (first 300 chars):")
                print(orig_desc)
                print(f"\nCLEANED (first 300 chars):")
                print(clean_desc)
                break
    
    print("\n" + "="*60)
    print("\nNEXT STEPS:")
    print("="*60)
    print("1. Generate new embeddings from cleaned data:")
    print(f"   python3 vectorize.py {output_file} embeddings_cleaned.pkl")
    print("\n2. Update API to use cleaned embeddings:")
    print("   Edit start_finetuned_api.sh to point to embeddings_cleaned.pkl")
    print("\n3. Restart the API server")

if __name__ == "__main__":
    main()
