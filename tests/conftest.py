import os
import pytest

os.environ.setdefault("JWT_SECRET", "test-secret-test-secret-test-secret-32")
os.environ.setdefault("GOOGLE_API_KEY", "test-key-not-used-in-unit-tests")
