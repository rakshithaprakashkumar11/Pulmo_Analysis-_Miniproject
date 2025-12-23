import os
import json
import zipfile
from pathlib import Path
from typing import Optional

class KaggleDownloader:
    def __init__(self, datasets_dir: str = 'datasets'):
        self.datasets_dir = Path(datasets_dir)
        self.datasets_dir.mkdir(exist_ok=True)

    def setup_kaggle_credentials(self, api_key: str, api_username: str):
        """Setup Kaggle API credentials"""
        kaggle_dir = Path.home() / '.kaggle'
        kaggle_dir.mkdir(exist_ok=True)

        credentials = {
            'username': api_username,
            'key': api_key
        }

        creds_file = kaggle_dir / 'kaggle.json'
        with open(creds_file, 'w') as f:
            json.dump(credentials, f)

        os.chmod(creds_file, 0o600)

    def download_lung_cancer_dataset(self) -> Optional[Path]:
        """
        Download lung cancer dataset from Kaggle
        Dataset: Lung Cancer CT/X-ray Images
        Popular datasets:
        - 'ajoykumardas/lung-cancer-ct-scan-data'
        - 'pankajjsh06/lung-cancer-data-v2'
        """
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi

            api = KaggleApi()
            api.authenticate()

            dataset_name = 'pankajjsh06/lung-cancer-data-v2'
            download_path = self.datasets_dir / 'lung_cancer'
            download_path.mkdir(exist_ok=True)

            print(f"Downloading {dataset_name}...")
            api.dataset_download_files(dataset_name, path=download_path, unzip=True)
            print(f"Dataset downloaded to {download_path}")

            return download_path

        except Exception as e:
            print(f"Error downloading dataset: {str(e)}")
            print("Please ensure Kaggle API credentials are configured")
            return None

    def extract_dataset(self, zip_path: str, extract_to: Optional[str] = None) -> Optional[Path]:
        """Extract downloaded dataset"""
        try:
            zip_file = Path(zip_path)
            if not zip_file.exists():
                print(f"Zip file not found: {zip_path}")
                return None

            extract_path = Path(extract_to) if extract_to else self.datasets_dir / zip_file.stem
            extract_path.mkdir(exist_ok=True, parents=True)

            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(extract_path)

            print(f"Dataset extracted to {extract_path}")
            return extract_path

        except Exception as e:
            print(f"Error extracting dataset: {str(e)}")
            return None

    def list_available_datasets(self):
        """List available lung cancer datasets on Kaggle"""
        datasets = [
            {
                'name': 'pankajjsh06/lung-cancer-data-v2',
                'description': 'Lung Cancer Data with CT scans and classifications'
            },
            {
                'name': 'ajoykumardas/lung-cancer-ct-scan-data',
                'description': 'CT Scan images for lung cancer detection'
            },
            {
                'name': 'kmader/lung-cancer-data',
                'description': 'Lung cancer detection dataset with multiple modalities'
            }
        ]
        return datasets
