#!/usr/bin/env python3
"""MCP server for the assistant team: read the team discussion and send messages.

Runs as the runtime account in its own Python environment (official MCP Python
SDK) and serves MCP over HTTPS (streamable HTTP, path /mcp) on all addresses
of the TRA host. Every request needs the bearer token. Clients: CCNG workers
on the same host (127.0.0.1) and the ansible.mcp smoke test from AAP over the
internal network.

Reason: no Ansible module or existing tool offers the team discussion over MCP.
Justification: [MCP server](../../README.md#mcp-server-for-ccng).

Configuration (environment, set by the systemd user unit):
  ASSISTANT_TEAM_ROOT   installation root (<home>/ac-agents)
  ASSISTANT_MCP_HOST    listen address
  ASSISTANT_MCP_PORT    listen port
  ASSISTANT_MCP_CERT    server certificate (PEM)
  ASSISTANT_MCP_KEY     server private key (PEM)
  ASSISTANT_MCP_TOKEN_FILE  file with the bearer token
"""
import hmac
import json
import os
import pathlib
import re
import socket
import sqlite3
import struct
import subprocess

import uvicorn
from mcp.server.mcpserver import MCPServer
# ToolError: the client sees the message; other exceptions show only
# "Error executing tool <name>".
from mcp.server.mcpserver.exceptions import ToolError

ROOT = pathlib.Path(os.environ['ASSISTANT_TEAM_ROOT'])
PROJECTS = ROOT / 'projects'
TEAM_COMMAND = ROOT / 'bin/team'
# Sender name of messages from CCNG in the team discussion.
SENDER = 'ccng'
# The role gateway accepts at most 65536 characters of message text.
MAX_TEXT = 65536
MAX_MESSAGES = 500
# Same pattern as project-names.py for active projects; archived names
# (with timestamp suffixes) are not served.
PROJECT_NAME = re.compile(r'[a-z0-9][a-z0-9_-]{0,39}')

server = MCPServer(
    name='assistant-team',
    instructions=(
        'Read the discussion of an assistant-team project and send messages to its roles. '
        'Roles cannot reply to ccng directly; read their answers with the messages tool.'))


def project_root(project):
    """The directory of an initialized project; refuse unknown names and symlinks."""
    if not isinstance(project, str) or not PROJECT_NAME.fullmatch(project):
        raise ToolError('Invalid project name: ' + repr(project))
    path = PROJECTS / project
    if path.is_symlink() or not (path / 'initialized').is_file():
        raise ToolError('No initialized project named ' + project + '. Use list_projects.')
    return path


def run_team(*arguments):
    """Run the team command (read-only subcommands) and return its output."""
    result = subprocess.run([str(TEAM_COMMAND), *arguments], capture_output=True, text=True,
                            timeout=60, env={**os.environ, 'NO_COLOR': '1'})
    if result.returncode:
        raise ToolError((result.stderr or result.stdout).strip() or 'team command failed')
    return result.stdout


def broker_request(project, request):
    """One request on the project's broker socket (length-prefixed JSON, as in connector-team.py)."""
    path = project_root(project) / 'broker.sock'
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(30)
        try:
            connection.connect(str(path))
        except (FileNotFoundError, ConnectionRefusedError):
            raise ToolError('Project ' + project + ' is not running. Start it with: team start ' + project) from None
        raw = json.dumps(request).encode()
        connection.sendall(struct.pack('!I', len(raw)) + raw)
        size = struct.unpack('!I', receive_exactly(connection, 4))[0]
        if size > 1048576:
            raise ToolError('Oversized broker response')
        return json.loads(receive_exactly(connection, size))


def receive_exactly(connection, size):
    data = b''
    while len(data) < size:
        chunk = connection.recv(size - len(data))
        if not chunk:
            raise ToolError('Broker closed the connection')
        data += chunk
    return data


@server.tool()
def list_projects() -> str:
    """List the initialized projects and their runtime status (running, stopped, ...)."""
    return run_team('list-projects')


@server.tool()
def status(project: str) -> str:
    """Show the state of a project and of each role (container, native CLI, profile)."""
    project_root(project)
    return run_team('status', project)


@server.tool()
def messages(project: str, limit: int = 50, after_id: int = 0) -> list[dict]:
    """Return discussion messages, oldest first.

    after_id=0 returns the last `limit` messages; after_id=N returns up to `limit`
    messages with an ID above N (use the last ID you saw to read only new ones).
    Fields: id, from, to (null: all roles), text, ask_id, in_reply_to, created_at (UTC)."""
    limit = min(max(int(limit), 1), MAX_MESSAGES)
    database = project_root(project) / 'db.sqlite'
    if database.is_symlink() or not database.is_file():
        raise ToolError('Project ' + project + ' has no discussion database')
    with sqlite3.connect('file:' + str(database) + '?mode=ro', uri=True) as connection:
        connection.row_factory = sqlite3.Row
        columns = 'id, from_agent AS "from", to_agent AS "to", text, ask_id, in_reply_to, created_at'
        if after_id > 0:
            rows = connection.execute('SELECT ' + columns + ' FROM messages WHERE id > ? ORDER BY id LIMIT ?',
                                      (int(after_id), limit)).fetchall()
        else:
            rows = list(reversed(connection.execute(
                'SELECT ' + columns + ' FROM messages ORDER BY id DESC LIMIT ?', (limit,)).fetchall()))
    return [dict(row) for row in rows]


@server.tool()
def summary(project: str) -> str:
    """Return the latest operator summary of the summarizer role (operator-reports/SUMMARY.md)."""
    reports = project_root(project) / 'operator-reports'
    path = reports / 'SUMMARY.md'
    if reports.is_symlink() or path.is_symlink():
        raise ToolError('Operator reports must not be symlinks')
    if not path.is_file():
        return 'No summary yet: the project has no summarizer role, or it has not written a report.'
    return path.read_text(encoding='utf-8', errors='replace')


@server.tool()
def send_message(project: str, role: str, text: str) -> str:
    """Send a message from ccng to one visible role of a running project and wake it.

    The message appears in the team discussion with sender ccng. Returns the message ID."""
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT:
        raise ToolError('Message text must be 1 to ' + str(MAX_TEXT) + ' characters')
    agents = broker_request(project, {'kind': 'list_agents'})
    # The broker registers exactly the visible roles of the project.
    visible = [agent.get('name') for agent in agents.get('agents', [])]
    if role not in visible:
        raise ToolError('Role ' + repr(role) + ' is not a visible role of ' + project + '. Visible: ' + ', '.join(visible))
    response = broker_request(project, {'kind': 'tell', 'from': SENDER, 'to': role, 'text': text, 'urgent': True})
    if response.get('kind') != 'tell_ack':
        raise ToolError('Broker refused the message: ' + str(response.get('message', response)))
    return 'Message ' + str(response['message_id']) + ' sent to ' + role + ' in ' + project + '.'


def require_token(app, token):
    """ASGI wrapper: every HTTP request needs "Authorization: Bearer <token>".

    A plain shared token (user decision 2026-12-22); the SDK's own bearer
    authentication expects an OAuth authorization server, which this demo does not have."""
    expected = ('Bearer ' + token).encode()

    async def wrapped(scope, receive, send):
        if scope['type'] == 'http':
            supplied = dict(scope['headers']).get(b'authorization', b'')
            if not hmac.compare_digest(supplied, expected):
                await send({'type': 'http.response.start', 'status': 401,
                            'headers': [(b'content-type', b'text/plain')]})
                await send({'type': 'http.response.body', 'body': b'Unauthorized\n'})
                return
        await app(scope, receive, send)
    return wrapped


def main():
    token = pathlib.Path(os.environ['ASSISTANT_MCP_TOKEN_FILE']).read_text().strip()
    if len(token) < 32:
        raise SystemExit('The MCP token must have at least 32 characters')
    host = os.environ['ASSISTANT_MCP_HOST']
    # Stateless with plain JSON responses: the tools need no session, and a
    # client (or the functional test) can call a tool with a single POST.
    application = server.streamable_http_app(host=host, stateless_http=True, json_response=True)
    uvicorn.run(require_token(application, token), host=host, port=int(os.environ['ASSISTANT_MCP_PORT']),
                ssl_certfile=os.environ['ASSISTANT_MCP_CERT'], ssl_keyfile=os.environ['ASSISTANT_MCP_KEY'],
                log_level='info')


if __name__ == '__main__':
    main()
