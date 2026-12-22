local utils = import 'utils.libjsonnet';

{
  uses_user_defaults: true,
  description: 'Control Sony headphones from CLI and the web browser.',
  keywords: ['bluetooth', 'command line', 'headphones', 'mdr', 'sony'],
  project_name: 'mdrtool',
  version: '0.0.1',
  want_main: true,
  want_flatpak: true,
  publishing+: { flathub: 'sh.tat.mdrtool' },
  security_policy_supported_versions: { '0.0.x': ':white_check_mark:' },
  github+: { pages_config+: { exclude+: ['webbt'] } },
  prettierignore: std.set(super.prettierignore + ['/webbt/dist/']),
  pyproject+: {
    tool+: {
      commitizen+: {
        version_files+: ['webbt/package.json'],
      },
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
          bleak: utils.latestPypiPackageVersionCaret('bleak'),
          defusedxml: utils.latestPypiPackageVersionCaret('defusedxml'),
          jeepney: utils.latestPypiPackageVersionCaret('jeepney'),
          niquests: utils.latestPypiPackageVersionCaret('niquests'),
          'niquests-cache': utils.latestPypiPackageVersionCaret('niquests-cache'),
          platformdirs: utils.latestPypiPackageVersionCaret('platformdirs'),
          pycryptodome: utils.latestPypiPackageVersionCaret('pycryptodome'),
          'pyobjc-framework-iobluetooth': {
            platform: 'darwin',
            version: utils.latestPypiPackageVersionCaret('pyobjc-framework-iobluetooth'),
          },
          'winrt-windows-devices-bluetooth': {
            platform: 'win32',
            version: utils.latestPypiPackageVersionCaret('winrt-windows-devices-bluetooth'),
          },
          'winrt-windows-devices-bluetooth-rfcomm': {
            platform: 'win32',
            version: utils.latestPypiPackageVersionCaret('winrt-windows-devices-bluetooth-rfcomm'),
          },
          'winrt-windows-networking': {
            platform: 'win32',
            version: utils.latestPypiPackageVersionCaret('winrt-windows-networking'),
          },
          'winrt-windows-networking-sockets': {
            platform: 'win32',
            version: utils.latestPypiPackageVersionCaret('winrt-windows-networking-sockets'),
          },
          'winrt-windows-storage-streams': {
            platform: 'win32',
            version: utils.latestPypiPackageVersionCaret('winrt-windows-storage-streams'),
          },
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
