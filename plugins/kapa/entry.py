# SPDX-License-Identifier: AGPL-3.0-only
"""KAPA Claude Code plugin bootstrap (stdio MCP). Standard library only.

Claude Code starts it as `<configured absolute Python 3.12> -I -B ${CLAUDE_PLUGIN_ROOT}/entry.py`.
It never downloads, never searches PATH or a virtual environment, and never falls back to
another slot or server. Until a prepared slot is opened by a separately authenticated
production promotion (not part of this package version), it serves one tool,
`kapa_setup_status`, that reports `setup_required` with the reasons and launch evidence.

The launch evidence (observed argv, interpreter, plugin root, entry digest, working
directories, the allowlisted environment keys a served runtime would receive) is also
written to `launch.json` in the plugin data directory so a host trial can check it.
"""
import hashlib
import json
import os
import platform
import sys
import tempfile

SERVER_ID = 'plugin:kapa:kapa'
TOOL = 'kapa_setup_status'
PYTHON = (3, 12)
# Environment a served runtime may inherit; everything else (PYTHON*, VIRTUAL_ENV,
# CONDA_PREFIX, UV_*, PIP_*, user site settings, tokens) is dropped.
PLATFORM_ENV = ('SYSTEMROOT', 'WINDIR', 'TEMP', 'TMP', 'TMPDIR', 'LANG', 'LC_ALL', 'LC_CTYPE')
ROWS = {('win32', 'amd64'): 'windows-x86-64', ('win32', 'x86_64'): 'windows-x86-64',
        ('linux', 'x86_64'): 'linux-x86-64', ('linux', 'aarch64'): 'linux-aarch64',
        ('darwin', 'arm64'): 'macos-arm64'}


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def contained(path, root):
    path, root = (os.path.normcase(os.path.realpath(x)) for x in (path, root))
    return path != root and path.startswith(root.rstrip(os.sep) + os.sep)


def load(path):
    with open(path, encoding='utf-8') as stream:
        return json.load(stream)


def inspect():
    """Launch checks and the status this package version can offer. No network, no writes but launch.json."""
    reasons = []
    project_cwd = os.getcwd()
    entry = os.path.realpath(__file__)
    root = os.environ.get('CLAUDE_PLUGIN_ROOT', '')
    data = os.environ.get('CLAUDE_PLUGIN_DATA', '')
    argv = list(getattr(sys, 'orig_argv', []))
    if sys.version_info[:2] != PYTHON:
        reasons.append('Python 3.12 required')
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode):
        reasons.append('interpreter must run with -I -B')
    if not argv or not os.path.isabs(argv[0]) or not os.path.isabs(sys.executable):
        reasons.append('absolute interpreter path required (no PATH search)')
    if not root or not os.path.isabs(root) or not contained(entry, root):
        reasons.append('entry is not inside CLAUDE_PLUGIN_ROOT')
    elif os.path.realpath(sys.argv[0]) != entry:
        reasons.append('entry path differs from argv')
    declared, version, runtime = [], None, None
    try:
        here = os.path.dirname(entry)
        declared = load(os.path.join(here, '.mcp.json'))['mcpServers']['kapa']['args']
        version = load(os.path.join(here, '.claude-plugin', 'plugin.json'))['version']
        runtime = load(os.path.join(here, 'runtime.json'))
    except (OSError, ValueError, KeyError, TypeError):
        reasons.append('plugin package files unreadable')
    row = ROWS.get((sys.platform, platform.machine().lower()))
    if row is None:
        reasons.append('unsupported platform')
    cwd = project_cwd
    if data and os.path.isabs(data):
        os.makedirs(data, exist_ok=True)
        os.chdir(data)  # a trusted directory, never the caller's project folder
        cwd = os.getcwd()
    else:
        reasons.append('CLAUDE_PLUGIN_DATA unavailable')
    if not runtime or runtime.get('release') is None or runtime.get('payload_sha256') is None:
        reasons.append('this plugin version pins no approved runtime')
    else:
        reasons.append('runtime preparation is not available in this plugin version; '
                       'no data is downloaded without separate consent')
    slot = os.path.join(cwd, 'slots', str((runtime or {}).get('payload_sha256')), str(row))
    env = {k: os.environ[k] for k in PLATFORM_ENV if k in os.environ}
    env.update(KAPA_TRANSPORT='stdio', KAPA_WORKSPACE=os.path.join(slot, 'sources'), KAPA_JOBS_DIR=os.path.join(cwd, 'jobs'))
    launch = dict(server_id=SERVER_ID, declared_args=declared, observed_argv=argv, python=sys.executable,
                  plugin_root=root, entry_realpath=entry, entry_sha256=digest(entry), cwd=cwd,
                  project_cwd=project_cwd, env_keys=sorted(env))
    status = dict(status='setup_required', reasons=reasons, plugin_version=version, row=row,
                  runtime=runtime, launch=launch)
    if data and os.path.isabs(data) and not record(cwd, status):
        status['reasons'].append('launch evidence not recorded')
    return status


def record(directory, status):
    """Atomically replace launch.json via a per-process temp file. Concurrent launches sharing the
    data directory never collide; the last complete record wins. Evidence is informational for the
    server (it serves setup_required either way), so a failed write is reported, never fatal."""
    try:
        fd, tmp = tempfile.mkstemp(dir=directory, prefix='launch.', suffix='.tmp')
    except OSError:
        return False
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
            json.dump(status, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
        os.replace(tmp, os.path.join(directory, 'launch.json'))
        return True
    except OSError:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        return False


def reply(message, result=None, error=None):
    body = {'jsonrpc': '2.0', 'id': message['id']}
    body.update({'error': error} if error else {'result': result})
    sys.stdout.write(json.dumps(body, ensure_ascii=False) + '\n')
    sys.stdout.flush()


def serve(status):
    tool = {'name': TOOL, 'description': 'KAPA 준비 상태(setup_required 이유와 기동 증거)를 보여준다. 내려받기나 설치를 하지 않는다.',
            'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False},
            'annotations': {'readOnlyHint': True, 'openWorldHint': False}}
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if not isinstance(message, dict) or 'id' not in message:
            continue  # notifications need no answer
        method = message.get('method')
        if method == 'initialize':
            requested = (message.get('params') or {}).get('protocolVersion', '2025-06-18')
            reply(message, {'protocolVersion': requested, 'capabilities': {'tools': {}},
                            'serverInfo': {'name': 'kapa', 'version': str(status['plugin_version'])},
                            'instructions': 'KAPA setup is required; call kapa_setup_status and report its reasons.'})
        elif method == 'ping':
            reply(message, {})
        elif method == 'tools/list':
            reply(message, {'tools': [tool]})
        elif method == 'tools/call' and (message.get('params') or {}).get('name') == TOOL:
            text = json.dumps(status, ensure_ascii=False, sort_keys=True)
            reply(message, {'content': [{'type': 'text', 'text': text}], 'structuredContent': status, 'isError': False})
        else:
            reply(message, error={'code': -32601, 'message': 'method not found'})


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', newline='\n')
    sys.stdin.reconfigure(encoding='utf-8')
    serve(inspect())
