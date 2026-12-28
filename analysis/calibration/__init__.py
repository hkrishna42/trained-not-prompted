"""The code T2.4 runs (T2.4a). It is frozen as one folder before T2.4 reads M5 (D-0301)."""
import os

# Set before a module here loads numpy: fits run side by side, so each keeps to one thread of macOS's Accelerate.
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
