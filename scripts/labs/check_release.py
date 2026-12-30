"""Exercise an isolated Compose release without modifying its existing messages."""

import argparse
import json
import os
import subprocess
from uuid import UUID, uuid4

import httpx

from .check_10 import PAYLOAD


# Read the exact bytes from the same volume even when the owner is stopped.
READ_VOLUME = """
import hashlib, json, os
from pathlib import Path
base = Path('/app/var')
assert os.access(base, os.R_OK) and any(l.split()[4] == str(base) for l in Path('/proc/self/mountinfo').read_text().splitlines())
files = {p.name: p.read_bytes() for p in (base / 'messages').glob('*.txt')}
registry = base / 'processed_ids.json'
raw = registry.read_bytes() if registry.exists() else b'{}'
assert {name[:-4]: hashlib.sha256(data).hexdigest() for name, data in files.items()} == json.loads(raw)
print(json.dumps({
    'files': {name: data.decode('utf-8') for name, data in files.items()},
    'registry': hashlib.sha256(raw).hexdigest()
}))
"""


def docker(*args):
    # Optional argv prefix for an engine in a separate WSL distribution.
    cli = json.loads(os.getenv('RELEASE_DOCKER', '["docker"]'))
    return subprocess.check_output(
        [*cli, *args], encoding='utf-8', timeout=60,
    ).strip()


def snapshot():
    owner = docker('compose', 'ps', '-aq', 'notify')
    if not owner or len(owner.splitlines()) != 1:
        raise RuntimeError('Требуется ровно один контейнер notify текущего проекта.')
    data = docker('run', '--rm', '--network', 'none', '--volumes-from', owner + ':ro',
                  'ri-notify:release22-good', 'python', '-c', READ_VOLUME)
    return json.loads(data)


def describe(label, state):
    print(label, sorted(state['files']))
    print('processed_ids.json, SHA-256:', state['registry'])


def exercise(client, step, key):
    api = 'http://127.0.0.1:' + os.getenv('PREDICT_PORT', '8080') + '/predict'
    notify = 'http://127.0.0.1:' + os.getenv('NOTIFY_PORT', '8001') + '/notifications'
    before = snapshot()
    describe('Файлы до запроса:', before)
    if step == 'state':
        return
    trace = str(uuid4())
    url, payload = api, PAYLOAD.copy()
    if step == 'invalid':
        payload['petal_width'] = 0
    if step in ('repeat', 'conflict', 'new', 'broken'):
        url = notify
        if step in ('new', 'broken'):
            key, text = str(uuid4()), 'Контрольное сообщение'
        else:
            text = before['files'][key + '.txt']
            if step == 'conflict':
                text += ' Изменение.'
        payload = {'message_id': key, 'text': text}
    print('POST', url, 'X-Request-ID:', trace)
    print(json.dumps(payload, ensure_ascii=False))
    try:
        response = client.post(url, json=payload, headers={'X-Request-ID': trace})
    except httpx.TransportError as exc:
        if step != 'broken':
            raise
        print('HTTP-сервис не ответил:', type(exc).__name__, str(exc))
    else:
        if step == 'broken':
            raise AssertionError('Неисправная версия неожиданно вернула HTTP-ответ.')
        result = response.json()
        print('HTTP', response.status_code, json.dumps(result, ensure_ascii=False))
        assert response.headers['X-Request-ID'] == trace
        if step == 'offline':
            assert (response.status_code, result['detail']) in {
                (503, 'notification_unreachable'), (504, 'notification_timeout'),
            }
            assert result['notification']['message_id'] == response.headers['X-Message-ID']
        else:
            expected = {'predict': 200, 'repeat': 200, 'conflict': 409, 'new': 201, 'invalid': 422}
            assert response.status_code == expected[step]
        if step == 'invalid':
            assert 'X-Message-ID' not in response.headers and 'notification' not in result
        if step == 'predict':
            assert result['request_id'] == trace and result['class_name'] == 'setosa'
            key = str(UUID(response.headers['X-Message-ID']))
            print('X-Message-ID:', key)
            text = "Прогноз Iris — setosa."
        if step in ('repeat', 'new'):
            status = 'duplicate' if step == 'repeat' else 'created'
            assert result == {'status': status, 'message_id': key, 'filename': key + '.txt'}
    after = snapshot()
    describe('Файлы после запроса:', after)
    if step in ('predict', 'new'):
        name = key + '.txt'
        assert name not in before['files'] and after['files'] == {**before['files'], name: text}
        assert before['registry'] != after['registry']
        print('Создан один файл:', name, text)
    else:
        assert before == after
        print('Имена, содержимое файлов и реестр не изменились.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('step', choices=['state', 'predict', 'repeat', 'conflict',
                                         'invalid', 'offline', 'broken', 'new'])
    parser.add_argument('message_id', nargs='?', type=UUID)
    args = parser.parse_args()
    if (args.step in ('repeat', 'conflict')) != (args.message_id is not None):
        parser.error('Для repeat и conflict укажите message_id. Остальные команды выполняются без него.')
    if not __debug__:
        parser.error('Проверки требуют Python без флага -O.')
    with httpx.Client(timeout=10, trust_env=False) as client:
        exercise(client, args.step, str(args.message_id))


if __name__ == '__main__':
    main()
