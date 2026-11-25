"""Check wrapper policies without launching Codex or destructive commands."""
import json
import os
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
WRAPPERS = [ROOT / 'installdir' / part / 'wrapper' for part in (
    'codex/0.164.0', 'codex_CHPC_local_model/0.153.4')]
PROFILES = [ROOT / 'installdir/codex' / version / 'etc/nono.json'
            for version in ('0.153.4_u24', '0.164.0_u24')]
BLOCKED = ('curl wget rsync scp sftp nc ncat telnet rm rmdir unlink '
           'ssh ftp lftp socat sudo su doas shred truncate chmod '
           'chown chgrp setfacl crontab').split()
NONO = '/uufs/chpc.utah.edu/sys/installdir/r8/nono/0.80.0/nono'


def bash(source, **kwargs):
    return subprocess.run(['bash', '-c', source], universal_newlines=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)


def wrapper_source(wrapper):
    source = (wrapper / 'codex').read_text()
    source = source.replace(
        'SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)',
        'SCRIPT_DIR=' + str(wrapper))
    source = source.replace('CODEX_REAL="$SCRIPT_DIR/../bin/codex-real"',
                            'CODEX_REAL=/bin/bash')
    source = source.replace('LINKER=/uufs/chpc.utah.edu/sys/etc/agents/codex_chpc_links.sh',
                            'LINKER=/nonexistent-chpc-test-linker')
    # The test host need not have either wrapper's deployed bwrap.
    source = source.replace('[[ ! -x "$BWRAP" ]]', '[[ ! -x /bin/bash ]]')
    return ("exec() { /usr/bin/python3 -c "
            "'import json,sys; print(json.dumps(sys.argv[1:]))' \"$@\"; }\n"
            + source)


class CodexWrapperTests(unittest.TestCase):
    def test_masks(self):
        mocks = ('command() { [[ "$1" == -v ]] && echo "/fake/$2"; }\n'
                 'readlink() { echo "$2"; }\n')
        for wrapper in WRAPPERS:
            with self.subTest(wrapper=str(wrapper)):
                result = bash(mocks + wrapper_source(wrapper))
                self.assertEqual(result.returncode, 0, result.stderr)
                argv = json.loads(result.stdout)
                mounts = [argv[i:i+3] for i in range(len(argv))]
                for name in BLOCKED:
                    self.assertIn(['--ro-bind', '/dev/null', '/fake/' + name], mounts)
                self.assertNotIn(['--ro-bind', '/dev/null', '/fake/git'], mounts)
                self.assertNotIn('guard-git', ' '.join(argv))
                self.assertNotIn(['--ro-bind', '/dev/null', '/fake/find'], mounts)
                self.assertEqual(len([arg for arg in argv if arg == '--ro-bind']),
                                 len(BLOCKED))

    def test_local_model_cannot_disable_masks(self):
        for setting in ('0', '1', ''):
            env = dict(os.environ, CHPC_CODEX_MASK_NETWORK=setting)
            result = bash(wrapper_source(WRAPPERS[1]), env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            argv = json.loads(result.stdout)
            self.assertEqual(argv[1:4], ['--dev-bind', '/', '/'])
            self.assertIn('--ro-bind', argv)

    def test_missing_bwrap_refuses_start(self):
        for wrapper in WRAPPERS[:1]:  # local-model wrapper has no bwrap check
            source = wrapper_source(wrapper).replace(
                '[[ ! -x /bin/bash ]]', '[[ ! -x /nonexistent-chpc-test-bwrap ]]')
            result = bash(source)
            self.assertEqual(result.returncode, 1)
            self.assertIn('refusing to start codex', result.stderr)
            self.assertEqual(result.stdout, '')

    def test_profile_command_lists(self):
        for profile in PROFILES:
            commands = json.loads(profile.read_text())['command_policies']['commands']
            for name in BLOCKED:
                edge = commands[name]['from']['session']
                self.assertEqual(edge['invocation_policy']['default'], 'deny')
            self.assertNotIn('git', commands)
            self.assertNotIn('find', commands)

    @unittest.skipUnless(Path(NONO).is_file(), 'deployed nono not available')
    def test_nono_policy_decisions(self):
        env = dict(os.environ, NONO_NO_UPDATE_CHECK='1', NONO_NO_PACK_UPDATE_HINTS='1')
        for profile in PROFILES:
            result = subprocess.run([NONO, 'profile', 'validate', str(profile)], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    universal_newlines=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name in BLOCKED:
                with self.subTest(profile=str(profile), command=name):
                    output = subprocess.check_output(
                        [NONO, 'why', '--profile', str(profile), '--json',
                         '--command', name, '--', '--help'], env=env,
                        universal_newlines=True)
                    self.assertEqual(json.loads(output)['status'], 'denied')



if __name__ == '__main__':
    unittest.main()
