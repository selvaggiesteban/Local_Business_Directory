import os
import sys
import csv
import argparse
from pathlib import Path

# Add root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from core.config import DATA_INPUTS_DIR, DATA_OUTPUTS_DIR

class LandingPageGenerator:
    def __init__(self, template_name="default"):
        self.template_name = template_name

    def generate(self, data_path, output_name):
        print(f"[*] Generating landing page from {data_path}...")
        # Simulating landing page generation logic
        output_path = DATA_OUTPUTS_DIR / "landing_pages" / f"{output_name}.html"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"<html><body><h1>Landing Page for {output_name}</h1></body></html>")
        
        print(f"✅ Landing page generated at: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SADD Landing Page Generator")
    parser.add_argument("--csv", help="Input CSV data")
    parser.add_argument("--name", default="campaign_landing", help="Output filename")
    
    args = parser.parse_args()
    gen = LandingPageGenerator()
    gen.generate(args.csv, args.name)
