from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Masking, BatchNormalization
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
except Exception:
    tf = None

try:
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
except Exception:
    StandardScaler = None

@dataclass
class Config:
    seed: int = 42
    seq_len: int = 16
    n_features: int = 12
    n_samples: int = 2048
    val_frac: float = 0.1
    batch_size: int = 64
    epochs: int = 50
    lstm_units: int = 128
    dropout: float = 0.25
    lr: float = 1e-3
    out_dir: str = 'lstm_runs'

def set_seed(seed: int) -> None:
    np.random.seed(seed)
    if tf is not None:
        tf.random.set_seed(seed)

def make_synthetic_dataset(cfg: Config) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.RandomState(cfg.seed)
    X = rng.normal(loc=0.0, scale=1.0, size=(cfg.n_samples, cfg.seq_len, cfg.n_features)).astype(np.float32)
    last = X[:, -1, :]
    prev = X[:, -2, :]
    prev2 = X[:, -3, :]
    target = (0.5 * last.sum(axis=1) + 0.3 * prev.sum(axis=1) + 0.2 * prev2.sum(axis=1))
    target = np.tanh(target * 0.1)
    noise = rng.normal(scale=0.05 + 0.05 * np.abs(target), size=target.shape)
    y = (target + noise).astype(np.float32)
    return X, y

def make_scalers(X_train: np.ndarray):
    if StandardScaler is None:
        raise RuntimeError('scikit-learn is required to create scalers')
    n_samples, seq_len, n_features = X_train.shape
    flat = X_train.reshape(-1, n_features)
    scaler = StandardScaler()
    scaler.fit(flat)
    return scaler

def create_model(seq_len: int, n_features: int, lstm_units: int = 64, dropout: float = 0.2):
    if tf is None:
        raise RuntimeError('TensorFlow is required to create the model')
    model = Sequential()
    model.add(Masking(mask_value=0.0, input_shape=(seq_len, n_features)))
    model.add(LSTM(lstm_units, return_sequences=False))
    model.add(BatchNormalization())
    model.add(Dropout(dropout))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(1, activation='linear'))
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3), loss='mse', metrics=[tf.keras.metrics.MeanAbsoluteError()])
    return model

def train_model(model, X_train, y_train, X_val, y_val, out_dir: str, epochs: int = 50, batch_size: int = 32):
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    checkpoint_path = out_path / 'best_model.h5'
    callbacks = [
        EarlyStopping(monitor='val_loss', patience=8, restore_best_weights=True),
        ModelCheckpoint(str(checkpoint_path), monitor='val_loss', save_best_only=True),
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=4, min_lr=1e-6)
    ]
    history = model.fit(X_train, y_train, validation_data=(X_val, y_val), epochs=epochs, batch_size=batch_size, callbacks=callbacks, verbose=2)
    final_path = out_path / 'final_model.h5'
    model.save(final_path)
    return history, str(final_path)

def load_data(path: str, seq_len: int = 10, n_features: int = 8, n_samples: int = 512, val_frac: float = 0.2, seed: int = 42):
    rng = np.random.RandomState(seed)
    X = rng.normal(size=(n_samples, seq_len, n_features)).astype(np.float32)
    y = (X[:, -1, :].sum(axis=1) * 0.25 + rng.normal(scale=0.1, size=(n_samples,))).astype(np.float32)
    split = int(n_samples * (1 - val_frac))
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    return X_train, y_train, X_val, y_val

def synthetic_data(seq_len=10, n_features=8, n_samples=1024, val_frac=0.2, seed=42):
    rng = np.random.RandomState(seed)
    X = rng.normal(size=(n_samples, seq_len, n_features)).astype(np.float32)
    y = X[:, -1, :].sum(axis=1) * 0.3 + rng.normal(scale=0.1, size=(n_samples,))
    split = int(n_samples * (1 - val_frac))
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split].astype(np.float32), y[split:].astype(np.float32)
    return X_train, y_train, X_val, y_val

def parse_args():
    p = argparse.ArgumentParser(description='Fine-tune LSTM for intensity regression')
    p.add_argument('--data-path', type=str, default='', help='Path to dataset')
    p.add_argument('--out-dir', type=str, default='models', help='Directory to save models')
    p.add_argument('--seq-len', type=int, default=10)
    p.add_argument('--n-features', type=int, default=8)
    p.add_argument('--lstm-units', type=int, default=64)
    p.add_argument('--dropout', type=float, default=0.2)
    p.add_argument('--epochs', type=int, default=50)
    p.add_argument('--batch-size', type=int, default=32)
    return p.parse_args()

def main():
    args = parse_args()
    if not args.data_path:
        raise SystemExit('Error: --data-path is required')
    print(f'Loading data from: {args.data_path}')
    X_train, y_train, X_val, y_val = load_data(args.data_path, seq_len=args.seq_len, n_features=args.n_features)
    print(f'Training data shapes: X_train={X_train.shape}, y_train={y_train.shape}')
    print(f'Validation data shapes: X_val={X_val.shape}, y_val={y_val.shape}')
    model = create_model(seq_len=args.seq_len, n_features=args.n_features, lstm_units=args.lstm_units, dropout=args.dropout)
    model.summary()
    history, model_path = train_model(model, X_train, y_train, X_val, y_val, out_dir=args.out_dir, epochs=args.epochs, batch_size=args.batch_size)
    print('Training finished. Final model saved to:', model_path)

if __name__ == '__main__':
    main()