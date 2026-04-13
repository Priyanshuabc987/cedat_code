"""
AWS Lambda handler entry point.
This file is used when deploying to AWS Lambda.
"""
import os
import sys

# Set Lambda environment flag before importing
os.environ["AWS_LAMBDA_FUNCTION_NAME"] = "cedat-backend"

# Add current directory to Python path
# This allows imports to work correctly
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Import handler from main module
# main.py should be in the same directory
from main import handler

# Export the handler for Lambda
# Lambda will call this handler function with event and context
__all__ = ['handler']
