from pathlib import Path
current_dir = Path.cwd()
import hashlib

class CacheStorage():
    def __init__(self, target_dir:str):
        self.target_dir = target_dir
        self.objects_dir = current_dir / self.target_dir / 'objects'
        self.metadata_dir = current_dir / self.target_dir / 'metadata'

        self.main_dir = current_dir / self.target_dir
        self.objects_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)

    def get_object_path(self, url):
        self.url = url
        hash_object = hashlib.sha256(url.encode('utf-8'))
        hex_digest = hash_object.hexdigest()
        self.object_path = self.objects_dir / hex_digest
        return self.object_path

    def get_metadata_path(self, url):
        self.url = urlgit
        hash_object = hashlib.sha256(url.encode('utf-8'))
        hex_digest = hash_object.hexdigest()
        self.metadata_path = self.objects_dir / hex_digest
        return self.metadata_path

cache = CacheStorage('cache')
print(cache.get_object_path('https://example.com'))
print(cache.get('https://example.com'))
