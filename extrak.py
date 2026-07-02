import zipfile
import os

def extract_zip(zip_path, extract_path=None):
    """
    Extract ZIP file to specified directory
    
    Args:
        zip_path (str): Path to ZIP file
        extract_path (str): Directory to extract to (default: same directory as ZIP)
    """
    if extract_path is None:
        extract_path = os.path.dirname(zip_path)
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        print(f"Berhasil extract: {zip_path} ke {extract_path}")
    except zipfile.BadZipFile:
        print(f"Error: {zip_path} bukan file ZIP yang valid")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Contoh penggunaan
    zip_file = "drive-download-20260625T035732Z-3-001.zip"  # Ganti dengan nama file ZIP Anda
    extract_zip(zip_file)
