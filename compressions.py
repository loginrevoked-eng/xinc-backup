import os
import gzip
import shutil
import zipfile
import tarfile
from enum import Enum
from pathlib import Path

class CompressionType(Enum):
    ZIP = "zip"
    TAR = "tar"
    GZIP = "gzip"




class Compressions:
    @staticmethod
    def zip(filepath):
        output_path = Path.cwd() / f"{Path(filepath).name}.zip"
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(filepath, os.path.basename(filepath))
        return str(output_path)

    @staticmethod
    def tar(filepath):
        output_path = Path.cwd() / f"{Path(filepath).name}.tar"
        with tarfile.open(output_path, 'w') as tf:
            tf.add(filepath, arcname=os.path.basename(filepath))
        return str(output_path)

    @staticmethod
    def gzip(filepath):
        path = Path(filepath)
        if path.is_dir():
            output_path = Path.cwd() / f"{path.name}.tar.gz"
            with tarfile.open(output_path, "w:gz") as tf:
                tf.add(path, arcname=os.path.basename(path))
        else:
            output_path = Path.cwd() / f"{path.name}.gz"
            with open(path, 'rb') as f_in:
                with gzip.open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        return str(output_path)

