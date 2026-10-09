#!/usr/bin/env python
"""Quick setup script: generate dataset and train model."""

import shutil
from pathlib import Path

from app.ml.data.dataset import generate_synthetic_aerodynamic_dataset, save_dataset
from app.ml.training.trainer import TrainingConfig, train_model

if __name__ == "__main__":
    # Create data directory
    data_dir = Path("data/processed")
    data_dir.mkdir(parents=True, exist_ok=True)

    # Generate synthetic dataset
    print("Generating synthetic aerodynamic dataset...")
    df = generate_synthetic_aerodynamic_dataset(n_samples=500, seed=42)
    dataset_path = data_dir / "synthetic_aerodynamic_v1.parquet"
    save_dataset(df, dataset_path)
    print(f"✓ Dataset saved to {dataset_path}")
    print(f"  Shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")

    # Train model
    print("\nTraining AeroMorphNet model...")
    output_dir = Path("artifacts/models/aeromorphnet_v1")
    
    # Clean if exists
    if output_dir.exists():
        shutil.rmtree(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)

    config = TrainingConfig(
        epochs=30,
        batch_size=32,
        learning_rate=0.001,
        test_size=0.2,
        val_size=0.2,
        seed=42,
    )

    results = train_model(
        dataset_path=dataset_path,
        output_dir=output_dir,
        config=config,
        device="cpu",
    )

    print(f"✓ Model trained and saved to {output_dir}")
    print(f"  Best validation loss: {results['metrics']['best_val_loss']:.4f}")
    print(f"  Test loss: {results['metrics']['test_loss']:.4f}")
    print("\n✓ Setup complete! Backend is ready for predictions.")
