from pathlib import Path
current_dir = Path.cwd()
import hashlib
import json

class CacheStorage():
    def __init__(self, target_dir:str):
        self.target_dir = target_dir
        self.objects_dir = current_dir / self.target_dir / 'objects'
        self.metadata_dir = current_dir / self.target_dir / 'metadata'

        self.main_dir = current_dir / self.target_dir
        self.objects_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)

    def cache_key(self, url):
        hash_object = hashlib.sha256(url.encode('utf-8'))
        hex_digest = hash_object.hexdigest()
        return hex_digest

    def get_object_path(self, url):
        hex_digest = self.cache_key(url)
        return self.objects_dir / f'{hex_digest}.bin'

    def get_metadata_path(self, url):
        hex_digest = self.cache_key(url)
        return self.metadata_dir / f'{hex_digest}.json'

    def store(self, url, bytes, metadata):
        object_path = self.get_object_path(url)
        metadata_path = self.get_metadata_path(url)

        object_path.write_bytes(bytes)

        with open(metadata_path, 'w', encoding='utf-8') as file:
            json.dump(metadata, file, indent=4)

cache = CacheStorage('cache')
print(cache.get_object_path('https://example.com'))
print(cache.get_metadata_path('https://example.com'))

# next implementation store()