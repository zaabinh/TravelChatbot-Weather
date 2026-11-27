"""
Regenerate metadata files with ACTUAL features from trained models
"""
import os
import json
import pickle
from pathlib import Path

MODEL_ROOT = "saved_models"
TARGETS = ["temp", "temp_max", "temp_min", "humidity", "rain_sum", "wind_speed", "cloud_cover"]

def extract_actual_features(model):
    """Extract actual feature names from a trained model"""
    if hasattr(model, 'named_steps'):
        # Pipeline with scaler
        scaler = model.named_steps.get('scaler')
        if scaler and hasattr(scaler, 'get_feature_names_out'):
            return list(scaler.get_feature_names_out())
    
    # Direct model with feature_names_in_
    if hasattr(model, 'feature_names_in_'):
        return list(model.feature_names_in_)
    
    return []

print("=" * 80)
print("REGENERATING METADATA WITH ACTUAL MODEL FEATURES")
print("=" * 80)

regions_processed = 0
for region_dir in os.listdir(MODEL_ROOT):
    region_path = os.path.join(MODEL_ROOT, region_dir)
    
    if not os.path.isdir(region_path):
        continue
    
    print(f"\n{region_dir}:")
    
    for target in TARGETS:
        model_file = os.path.join(region_path, f"model_{target}.pkl")
        metadata_file = os.path.join(region_path, f"model_{target}.metadata.json")
        
        if not os.path.exists(model_file):
            continue
        
        try:
            # Load model
            with open(model_file, 'rb') as f:
                model = pickle.load(f)
            
            # Extract actual features
            features = extract_actual_features(model)
            
            if not features:
                print(f"  [ERROR] {target}: Could not extract features")
                continue
            
            # Create metadata
            metadata = {
                "metadata_version": "2.0.0",
                "generated_at": "2025-12-31T13:00:00",
                "source": "actual_model_inspection",
                "region": region_dir,
                "target": target,
                "features": sorted(features),
                "feature_count": len(features),
                "note": "Features extracted directly from trained model"
            }
            
            # Save metadata
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            print(f"  [OK] {target:12} ({len(features):2} features)")
            regions_processed += 1
            
        except Exception as e:
            print(f"  [ERROR] {target}: {e}")

print(f"\n{'=' * 80}")
print(f"✓ Updated {regions_processed} metadata files with actual model features")
print(f"{'=' * 80}")
