from datasets import load_dataset

DATASET_ID = "google-research-datasets/go_emotions"
DATASET_CONFIG = "simplified"

def load_go_emotions():
    """Load the curated GoEmotions multi-label dataset and predefined splits."""
    return load_dataset(DATASET_ID, DATASET_CONFIG)
