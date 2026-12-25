set -eo pipefail
sed 's@  code/final-uora.cc@  locked/code/final-uora.cc@' protocol.sha256 | sha256sum -c -
sha256sum -c power.sha256
sha256sum -c edge.sha256
