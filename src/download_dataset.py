"""
Download dan persiapkan Indonesian Legal Q&A dataset dari Hugging Face.

Usage:
    python src/download_dataset.py

Output:
    data/indonesian_legal_qa.parquet  - Full dataset
    data/sample_data.json             - Sample 50 rows untuk testing cepat
"""

import json
from pathlib import Path

from datasets import load_dataset
from tqdm import tqdm

from src.config import DATASET_NAME, DATA_DIR, HF_TOKEN


def download_dataset():
    """Download Indonesian Legal QA dataset dari HuggingFace."""
    print("=" * 60)
    print(f"📥 Downloading dataset: {DATASET_NAME}")
    print("=" * 60)
    print("Pertama kali download butuh ~1-2 menit (34.7 MB)")
    print("Berikutnya akan dari cache (instant).\n")

    # Download dataset
    if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
        dataset = load_dataset(DATASET_NAME, token=HF_TOKEN)
    else:
        dataset = load_dataset(DATASET_NAME)

    print(f"✅ Dataset downloaded!")
    print(f"📊 Total samples: {len(dataset['train'])}")
    print(f"📋 Features: {list(dataset['train'].features.keys())}")

    return dataset


def explore_dataset(dataset):
    """Tampilkan informasi dataset."""
    print("\n" + "=" * 60)
    print("🔍 Dataset Exploration")
    print("=" * 60)

    train_data = dataset['train']
    print(f"Total rows: {len(train_data):,}")
    print(f"Columns: {list(train_data.features.keys())}")

    print("\n📝 Sample data (first 2 rows):")
    print("-" * 60)
    for i in range(min(2, len(train_data))):
        sample = train_data[i]
        print(f"\nRow {i + 1}:")
        for key, value in sample.items():
            value_str = str(value)
            if len(value_str) > 200:
                value_str = value_str[:200] + "..."
            print(f"  {key}: {value_str}")
        print("-" * 60)


def save_full_dataset(dataset, output_path: Path):
    """Save full dataset ke parquet untuk efficient loading."""
    print(f"\n💾 Saving full dataset to: {output_path}")
    df = dataset['train'].to_pandas()
    df.to_parquet(output_path, index=False)
    print(f"✅ Saved {len(df):,} rows ({output_path.stat().st_size / 1024 / 1024:.1f} MB)")


def save_sample_data(dataset, output_path: Path, n_samples: int = 50):
    """Save sample data ke JSON untuk testing cepat."""
    print(f"\n💾 Saving {n_samples} samples to: {output_path}")
    samples = []
    for i in range(min(n_samples, len(dataset['train']))):
        sample = dataset['train'][i]
        # Convert all values to string for JSON serialization
        samples.append({k: str(v) for k, v in sample.items()})

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(samples, f, ensure_ascii=False, indent=2)
    print(f"✅ Saved {len(samples)} sample rows")


def main():
    """Main execution."""
    # Download dataset
    dataset = download_dataset()

    # Explore
    explore_dataset(dataset)

    # Save dataset
    full_path = DATA_DIR / "indonesian_legal_qa.parquet"
    save_full_dataset(dataset, full_path)

    sample_path = DATA_DIR / "sample_data.json"
    save_sample_data(dataset, sample_path, n_samples=50)

    print("\n" + "=" * 60)
    print("🎉 Dataset siap digunakan!")
    print("=" * 60)
    print(f"📁 Full dataset: {full_path}")
    print(f"📁 Sample data: {sample_path}")
    print("\n👉 Next step: jalankan notebook 01_explore_dataset.ipynb")


if __name__ == "__main__":
    main()
