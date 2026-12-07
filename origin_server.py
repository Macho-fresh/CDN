import aiohttp
import asyncio
from aiohttp import web
import hashlib


async def origin_server(request):
    print(f'sending response to {request}')
    text='Hello World'
    e_tag = hashlib.sha256(text.encode('utf-8')).hexdigest()
    for k,v in request.headers.items():
        if k.lower() == 'if-none-match':
            if v == e_tag:
                return web.Response(status=304, headers={'ETag': e_tag})
            else:
                return web.Response(status=200, text=text, headers={'ETag': e_tag})
    return web.Response(text=text, headers={'ETag': e_tag})

app = web.Application()
app.add_routes([web.get('/origin', origin_server)])

web.run_app(app, host='127.0.0.1', port=8000)