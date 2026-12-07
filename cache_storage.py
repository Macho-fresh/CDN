from pathlib import Path
current_dir = Path.cwd()
import hashlib
import json
import time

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

    def store(self, url, content, metadata):
        object_path = self.get_object_path(url)
        metadata_path = self.get_metadata_path(url)

        object_path.write_bytes(content)

        with open(metadata_path, 'w', encoding='utf-8') as file:
            json.dump(metadata, file, indent=4)

    def get(self, url):
        metadata_file = self.get_metadata_path(url)
        object_file =  self.get_object_path(url)

        
        if metadata_file.exists() and object_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
                fresh = time.time() <= data['cached_at'] + data['ttl']
                if fresh:
                    return {'metadata':data, 'data':Path(object_file).read_bytes(), 'status': 'FRESH'}
                else:
                    return {'metadata':data, 'data':Path(object_file).read_bytes(), 'status': 'STALE'}

        else:
            return 'MISS'

    def delete(self, url):
        metadata_file = self.get_metadata_path(url)
        object_file =  self.get_object_path(url)

        if metadata_file.exists():
            metadata_file.unlink(missing_ok=True)

            return 'DELETED'
        if object_file.exists():
            object_file.unlink(missing_ok=True)

            return 'DELETED'
        else:
            return 'CACHE ENTRY NOT FOUND'


cache = CacheStorage('cache')
# print(cache.get('https://example.com'))
# print(time.time())
# next implementation store()