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
      ruff+: {
        lint+: {
          ignore+: ['unused-function-parameter', 'unused-method-parameter',
                    'unused-static-method-parameter'],
          'per-file-ignores'+: {
            'mdrtool/features.py': ['magic-value-comparison'],
            'mdrtool/firmware.py': ['magic-value-comparison'],
            'mdrtool/protocol.py': ['magic-value-comparison'],
            'mdrtool/transport.py': ['start-process-with-partial-path'],
            'tests/conftest.py': ['unused-class-method-parameter', 'unused-self'],
            'tests/test_protocol.py': ['unused-class-method-parameter', 'unused-self'],
          },
        },
      },
      poetry+: {
        dependencies+: {
          requests: utils.latestPypiPackageVersionCaret('requests'),
        },
        group+: {
          dev+: {
            dependencies+: {
              'types-requests': utils.latestPypiPackageVersionCaret('types-requests'),
            },
          },
          tests+: {
            dependencies+: {
              'requests-mock': utils.latestPypiPackageVersionCaret('requests-mock'),
            },
          },
        },
      },
    },
  },
}
