import os
import aiohttp
async def request(path, method='GET'):
    async with aiohttp.ClientSession(connector=aiohttp.UnixConnector(path=os.environ['SUPERVISOR_SOCKET']),timeout=aiohttp.ClientTimeout(total=20)) as session:
        async with session.request(method,'http://localhost'+path) as response:
            response.raise_for_status()
            result=await response.json()
            if result.get('result')!='ok':
                raise ValueError('Supervisor API error')
            return result.get('data',{})
