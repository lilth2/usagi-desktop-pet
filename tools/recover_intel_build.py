"""Bounded macOS provisioning recovery; never retry application check failures."""
import json
import os
import time
import urllib.error
import urllib.request


def retryable(jobs, annotations):
    """Only known infrastructure failures qualify, never an unexplained exit 1."""
    if jobs and all(not j.get('runner_name') and not j.get('steps') for j in jobs):
        return any('not acquired by Runner' in a.get('message', '') for a in annotations)
    permitted = {'Verify build-machine network', 'Run actions/checkout@v7',
                 'Install packaging dependencies', 'Upload Intel installer and check report',
                 'Retry installer and report upload'}
    failed = [s['name'] for j in jobs for s in j.get('steps', [])
              if s.get('conclusion') == 'failure']
    return bool(failed) and all(name in permitted for name in failed)


def main():
    base = 'https://api.github.com/repos/' + os.environ['GH_REPOSITORY']
    headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
               'Accept': 'application/vnd.github+json', 'Cache-Control': 'no-cache'}

    def api(path, data=None):
        payload = None if data is None else json.dumps(data).encode()
        # GET retries are safe. Do not automatically repeat a potentially
        # successful workflow dispatch and accidentally create duplicate builds.
        for attempt in range(4 if data is None else 1):
            try:
                request = urllib.request.Request(base + path, data=payload, headers=headers)
                with urllib.request.urlopen(request, timeout=30) as response:
                    body = response.read()
                    return json.loads(body) if body else None
            except (urllib.error.URLError, TimeoutError):
                if attempt == (3 if data is None else 0):
                    raise
                time.sleep(5 * (attempt + 1))

    for attempt in range(1, 4):
        request_id = os.environ['RECOVERY_ID'] + '-attempt-' + str(attempt)
        api('/actions/workflows/macos-intel-package.yml/dispatches',
            {'ref': os.environ['DISPATCH_REF'],
             'inputs': {'runner': 'macos-15-intel', 'build_request': request_id}})
        deadline = time.monotonic() + 120
        run = None
        while time.monotonic() < deadline:
            runs = api('/actions/workflows/macos-intel-package.yml/runs?per_page=30&fresh=' + str(time.time_ns()))
            run = next((r for r in runs['workflow_runs']
                        if r['display_title'] == 'Intel Mac ' + request_id
                        and r['head_sha'] == os.environ['BUILD_REF']), None)
            if run:
                break
            time.sleep(5)
        if not run:
            raise RuntimeError('Dispatch response received but correlated run was not found; stopping to avoid duplicates.')
        print(f"Attempt {attempt}: {run['html_url']}", flush=True)
        with open(os.environ.get('GITHUB_STEP_SUMMARY', os.devnull), 'a') as summary:
            summary.write(f"\nAttempt {attempt}: [{run['id']}]({run['html_url']})\n")
        deadline = time.monotonic() + 28 * 60
        previous = None
        while time.monotonic() < deadline:
            run = api('/actions/runs/' + str(run['id']) + '?fresh=' + str(time.time_ns()))
            if run['status'] != previous:
                print('Native build:', run['status'], run['conclusion'], flush=True)
                previous = run['status']
            if run['status'] == 'completed':
                break
            time.sleep(20)
        if run['status'] != 'completed':
            raise RuntimeError('Native build still running; stopping recovery without starting another copy.')
        if run['conclusion'] == 'success':
            print('Verified native Intel installer is available at ' + run['html_url'], flush=True)
            return
        jobs = api('/actions/runs/' + str(run['id']) + '/jobs')['jobs']
        annotations = []
        for job in jobs:
            annotations.extend(api('/check-runs/' + str(job['id']) + '/annotations'))
        if not retryable(jobs, annotations):
            raise RuntimeError('Non-infrastructure failure: inspect native build logs; refusing blind retries.')
        print('Confirmed infrastructure failure; retrying within the three-attempt limit.', flush=True)
        if attempt < 3:
            time.sleep(30)
    raise RuntimeError('No successful build after three infrastructure attempts. A macOS 15 Intel runner is still required.')


if __name__ == '__main__':
    main()
