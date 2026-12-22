#!/usr/bin/env python3
"""Functional check of the MCP server, run on the same host like a CCNG worker.

Connects over HTTPS to the local server with the official MCP client, the
bearer token and the self-signed certificate as the only trust anchor, then:
  1. a request without the token is refused (HTTP 401);
  2. the five tools are offered;
  3. list_projects works; for each running project, status and the last 5
     messages (like `team watch -5`) are read and printed;
  4. send_message refuses an unknown project with a clear message.
Read-only: it never sends a message to a real team. Exit status 0 = pass.

Reason: ansible.mcp runs on the automation controller and cannot reach a
server that listens only on localhost (user decision 2026-12-22).
Justification: [MCP server](../../README.md#mcp-server-for-ccng).

Configuration (environment, as for the server): ASSISTANT_MCP_PORT,
ASSISTANT_MCP_CERT, ASSISTANT_MCP_TOKEN_FILE.
"""
import asyncio
import os
import pathlib
import ssl
import sys

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

URL = 'https://127.0.0.1:' + os.environ['ASSISTANT_MCP_PORT'] + '/mcp'
EXPECTED_TOOLS = ['list_projects', 'messages', 'send_message', 'status', 'summary']


def text_of(result):
    return '\n'.join(item.text for item in result.content if getattr(item, 'text', None) is not None)


def running_projects(listing):
    """Project names whose status is "running" in the `team list-projects` table."""
    rows = [line.split() for line in listing.splitlines()[1:]]
    return [row[0] for row in rows if len(row) == 2 and row[1] == 'running']


async def check(trust, token):
    async with httpx2.AsyncClient(verify=trust) as anonymous:
        response = await anonymous.post(URL, json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'})
        assert response.status_code == 401, 'request without token: HTTP ' + str(response.status_code)
    print('PASS request without token refused (401)')

    headers = {'Authorization': 'Bearer ' + token}
    async with httpx2.AsyncClient(verify=trust, headers=headers) as http_client:
        async with Client(streamable_http_client(URL, http_client=http_client)) as client:
            tools = sorted(tool.name for tool in (await client.list_tools()).tools)
            assert tools == EXPECTED_TOOLS, 'tools: ' + str(tools)
            print('PASS tools offered: ' + ', '.join(tools))

            listing = await client.call_tool('list_projects', {})
            assert not listing.is_error, text_of(listing)
            projects = running_projects(text_of(listing))
            print('PASS list_projects; running: ' + (', '.join(projects) or 'none'))

            for project in projects:
                status = await client.call_tool('status', {'project': project})
                assert not status.is_error, text_of(status)
                messages = await client.call_tool('messages', {'project': project, 'limit': 5})
                assert not messages.is_error, text_of(messages)
                print('PASS status and last 5 messages of ' + project)
                print(text_of(status))
                print(text_of(messages))

            refused = await client.call_tool('send_message', {'project': 'mcp-test-absent', 'role': 'lead', 'text': 'test'})
            assert refused.is_error and 'No initialized project named mcp-test-absent' in text_of(refused), text_of(refused)
            print('PASS send_message refuses an unknown project')


def main():
    trust = ssl.create_default_context(cafile=os.environ['ASSISTANT_MCP_CERT'])
    token = pathlib.Path(os.environ['ASSISTANT_MCP_TOKEN_FILE']).read_text().strip()
    try:
        asyncio.run(check(trust, token))
    except AssertionError as failure:
        print('FAIL ' + str(failure))
        sys.exit(1)


if __name__ == '__main__':
    main()
