#!/usr/bin/env python3
"""Launch both development servers and supervise their process trees."""
import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
CHILDREN = []
STOP = False


def stop_requested(signum, frame):
    global STOP
    STOP = True


def spawn(args, cwd):
    options = {"start_new_session": True} if os.name != "nt" else {
        "creationflags": subprocess.CREATE_NEW_PROCESS_GROUP
    }
    process = subprocess.Popen(args, cwd=cwd, **options)
    CHILDREN.append(process)
    return process


def send(process, force=False):
    try:
        if os.name == "nt":
            if force:
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], check=False)
            elif process.poll() is None:
                process.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            os.killpg(process.pid, signal.SIGKILL if force else signal.SIGTERM)
    except ProcessLookupError:
        pass


def cleanup():
    for child in reversed(CHILDREN):
        send(child)
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and any(c.poll() is None for c in CHILDREN):
        time.sleep(0.1)
    # Also catch descendants whose parent exited before the timeout.
    for child in reversed(CHILDREN):
        send(child, force=True)
    for child in CHILDREN:
        child.wait()


def run_step(args, cwd):
    child = spawn(args, cwd)
    while child.poll() is None:
        if STOP:
            raise InterruptedError
        time.sleep(0.1)
    if child.returncode:
        raise RuntimeError(f"Command failed ({child.returncode}): {' '.join(args)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        from dotenv import load_dotenv
    except ImportError:
        parser.error('Install api/requirements-dev.txt in a virtual environment first.')
    if not (ROOT / '.env').exists():
        parser.error('Copy .env.example to .env first.')
    load_dotenv(ROOT / '.env')
    required = ('API_HOST', 'API_PORT', 'WEB_HOST', 'WEB_PORT')
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        parser.error(f"Missing required configuration in root .env: {', '.join(missing)}")
    npm = shutil.which('npm')
    if not npm or not (ROOT / 'web/node_modules').is_dir():
        parser.error('Install Node.js 24+ and run npm ci inside web first.')
    signal.signal(signal.SIGINT, stop_requested)
    signal.signal(signal.SIGTERM, stop_requested)
    if os.name == 'nt':
        signal.signal(signal.SIGBREAK, stop_requested)
    exit_code = 0
    try:
        run_step([sys.executable, '-m', 'alembic', 'upgrade', 'head'], ROOT / 'api')
        if STOP:
            raise InterruptedError
        spawn([sys.executable, '-m', 'uvicorn', 'main:app', '--reload', '--host', os.environ['API_HOST'],
               '--port', os.environ['API_PORT']], ROOT / 'api')
        spawn([npm, 'run', 'dev'], ROOT / 'web')
        print('Development servers launched. Press Ctrl+C to stop both.', flush=True)
        while not STOP:
            for child in CHILDREN[-2:]:
                if child.poll() is not None:
                    raise RuntimeError(f'Development server exited ({child.returncode})')
            time.sleep(0.2)
    except InterruptedError:
        pass
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        exit_code = 1
    finally:
        cleanup()
        print('Development stopped.', flush=True)
    return exit_code


if __name__ == '__main__':
    sys.exit(main())
