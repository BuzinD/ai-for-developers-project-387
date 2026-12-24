#!/usr/bin/env bash
set -euo pipefail

curl -fsSL https://registry.npmjs.org/opencode-linux-x64-baseline/-/opencode-linux-x64-baseline-1.19.6.tgz -o "$RUNNER_TEMP/cli.tgz"
digest=e75e22d5c8fc64672040a5e0dc4a807b6615579203ec42b7bba2ee22ab123e1a559d60f05a38897a363384e5876d1318a5f6d56ede831da6ecf4151bc079fbce
echo "$digest  $RUNNER_TEMP/cli.tgz" | sha512sum -c -
tar -xzf "$RUNNER_TEMP/cli.tgz" -C "$RUNNER_TEMP" package/bin/opencode
echo "$RUNNER_TEMP/package/bin" >> "$GITHUB_PATH"
