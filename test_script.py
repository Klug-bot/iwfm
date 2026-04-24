import os
import sys

# Test script to see if python exception handling handles mocked exceptions identically.
class CustomError(Exception):
    pass

try:
    raise OSError("mocked")
except (PermissionError, OSError) as e:
    print(f"Caught: {type(e)}")
    raise CustomError("Raised after catching")
