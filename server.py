import aiohttp
import asyncio
from aiohttp import web
from multidict import CIMultiDictProxy, CIMultiDict
from cache_storage import CacheStorage
import time
import hashlib
import json

origin = 'http://127.0.0.1:8000'

def filter_headers(headers, extra_headers=None):
    filtered_headers = CIMultiDict()

    to_remove = ['connection', 'transfer-encoding', 'keep-alive', 'upgrade']
    for k,v in headers:
        if k.lower() == 'connection':
            extra = v.split(',')
            for i in extra:
                to_remove.append(i.lower().strip())
    if extra_headers:
        to_remove.extend(extra_headers)

    for k,v in headers:
        if k.lower() not in to_remove:
            filtered_headers.add(k,v)
    filtered_headers = CIMultiDictProxy(filtered_headers)
    return filtered_headers


cache = CacheStorage('cache')

async def edge_server(request):
    async with aiohttp.ClientSession() as session:
        body = await request.read()
        headers = request.headers.items()
        
        client_headers = filter_headers(headers, extra_headers={'host'})
        if request.method == 'GET':
            url = f'{origin}{request.path_qs}'
            to_return = cache.get(url)
            # print(to_return)
            if to_return == 'MISS':
                async with session.request(request.method, f'{origin}{request.path_qs}', data=body, headers = client_headers) as response:
                    body = await response.read()
                    h = response.headers.items()
                    origin_headers = filter_headers(h)
                    cached_at = time.time()
                    print(body)
                    cache.store(url=url, content=body, metadata={'ttl': 60, 'cached_at': cached_at, 'headers':dict(origin_headers), 'status': response.status})

                    return web.Response(body=body, status = response.status, headers=origin_headers)
            if to_return['status'] == 'FRESH':
                return web.Response(body = to_return['data'], status=to_return['metadata']['status'], headers=to_return['metadata']['headers'])
            if to_return['status'] == 'STALE':
                e_tag = to_return['metadata']['headers']['Etag']
                new_headers = CIMultiDict(client_headers)
                new_headers.extend({"If-None-Match": e_tag})
                h = CIMultiDictProxy(new_headers)
                metadata_path = cache.get_metadata_path(url)
                # print(h)
                async with session.request(request.method, f'{origin}{request.path_qs}', data=body, headers = h) as response:
                    body = await response.read()
                    print(response)
                    ttl = 60
                    cached_at = time.time()
                    status = response.status
                    data = {
                        "ttl" : ttl,
                        "cached_at": cached_at,
                        "status": status,
                        "headers": dict(response.headers)
                    }
                    if response.status == 304:
                        data2 = {}
                        with open(metadata_path, 'r', encoding='utf-8') as file:
                            data2 = json.load(file)
                        
                        data2['cached_at'] = cached_at

                        with open(metadata_path, 'w', encoding='utf-8') as file:
                            json.dump(data2, file, indent=4)
                            
                        return web.Response(body = to_return['data'], status=to_return['metadata']['status'], headers=to_return['metadata']['headers'])
                    
                    elif response.status == 200:
                        cache.store(url, body, data)
                        return web.Response(body = body, status=response.status, headers=response.headers)

                            
app = web.Application()
app.add_routes([web.route('*', '/{tail:.*}', edge_server)])

web.run_app(app)