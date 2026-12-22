local utils = import 'utils.libjsonnet';

{
  uses_user_defaults: true,
  description: 'Control Sony MDR ("Tandem") Bluetooth headphones from the command line.',
  keywords: ['bluetooth', 'command line', 'headphones', 'mdr', 'sony'],
  project_name: 'mdrtool',
  version: '0.0.0',
  want_main: true,
  want_flatpak: true,
  publishing+: { flathub: 'sh.tat.mdrtool' },
  security_policy_supported_versions: { '0.0.x': ':white_check_mark:' },
  pyproject+: {
    tool+: {
      coverage+: {
        report+: {
          fail_under: 100,
        },
      },
      pytest+: {
        ini_options+: {
          asyncio_default_fixture_loop_scope: 'function',
          asyncio_mode: 'strict',
        },
      },
      ruff+: {
        lint+: {
          ignore+: ['unused-function-parameter', 'unused-method-parameter',
                    'unused-static-method-parameter'],
          'per-file-ignores'+: {
            'mdrtool/main.py'+: ['boolean-annotated-positional-parameter'],
            'mdrtool/features.py': ['magic-value-comparison'],
            'mdrtool/firmware.py': ['async-function-with-timeout', 'magic-value-comparison',
                                    'suspicious-pycrypto-import'],
            'mdrtool/protocol.py': ['async-function-with-timeout', 'magic-value-comparison'],
            'mdrtool/transport.py': ['async-function-with-timeout',
                                     'boolean-positional-value-in-call',
                                     'start-process-with-partial-path'],
            'tests/conftest.py': ['boolean-positional-value-in-call',
                                  'unused-class-method-parameter', 'unused-self'],
            'tests/test_features.py': ['unused-async'],
            'tests/test_firmware.py': ['suspicious-pycrypto-import'],
            'tests/test_main.py': ['suspicious-pycrypto-import'],
            'tests/test_protocol.py': ['unused-class-method-parameter', 'unused-self'],
            'tests/test_transport.py': ['boolean-positional-value-in-call'],
          },
        },
      },
      poetry+: {
        dependencies+: {
          defusedxml: utils.latestPypiPackageVersionCaret('defusedxml'),
          niquests: utils.latestPypiPackageVersionCaret('niquests'),
          'niquests-cache': utils.latestPypiPackageVersionCaret('niquests-cache'),
          platformdirs: utils.latestPypiPackageVersionCaret('platformdirs'),
          pycryptodome: utils.latestPypiPackageVersionCaret('pycryptodome'),
        },
        group+: {
          dev+: {
            dependencies+: {
              'types-defusedxml': utils.latestPypiPackageVersionCaret('types-defusedxml'),
            },
          },
          tests+: {
            dependencies+: {
              'niquests-mock': utils.latestPypiPackageVersionCaret('niquests-mock'),
              'pytest-asyncio': utils.latestPypiPackageVersionCaret('pytest-asyncio'),
            },
          },
        },
      },
    },
  },
}
