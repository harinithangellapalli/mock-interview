import sys
import asyncio
sys.path.append('.')
from uploded import extract_info_from_resume

def test():
    text = "John Doe\njohn.doe@example.com\nSoftware Engineer with 5 years of experience."
    try:
        info = extract_info_from_resume(text)
        print("Extracted Info:", info)
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test()
