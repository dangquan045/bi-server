import asyncio
import requests
import functools


async def get_async(url: str, headers: dict = {}) -> requests.Response:
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        functools.partial(
            requests.get,
            url=url,
            headers=headers
        )
    )

    return response


async def post_async(url: str, headers: dict = {}, data: dict = {}) -> requests.Response:
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        functools.partial(
            requests.post,
            url=url,
            headers=headers,
            data=data
        )
    )

    return response


async def put_async(url: str, headers: dict = {}, data: dict = {}) -> requests.Response:
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        functools.partial(
            requests.put,
            url=url,
            headers=headers,
            data=data
        )
    )

    return response


async def patch_async(url: str, headers: dict = {}, data: dict = {}) -> requests.Response:
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        functools.partial(
            requests.patch,
            url=url,
            headers=headers,
            data=data
        )
    )

    return response


async def delete_async(url: str, headers: dict = {}) -> requests.Response:
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        functools.partial(
            requests.delete,
            url=url,
            headers=headers
        )
    )

    return response
