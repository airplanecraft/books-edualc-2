"""Exercise chapter 2 configuration (__main__).
Book: Chapter 2, section 2.1
Run: python lab.py test all
"""
import argparse
from console import session

parser = argparse.ArgumentParser()
parser.add_argument("--learn", action="store_true")
parser.add_argument("--project")
args = parser.parse_args()
try:
    session(args.project)
except ValueError as error:
    parser.exit(1, str(error) + "\n")
