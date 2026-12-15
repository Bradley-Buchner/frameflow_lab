#!/bin/sh
# Downloads MaxCluster and builds a Docker image from it
# Run this before diversity.py.
set -eu
cd "$(dirname "$0")/.."

mkdir -p evaluation/maxcluster
curl -fL -o evaluation/maxcluster/maxcluster64bit https://www.sbg.bio.ic.ac.uk/maxcluster/maxcluster64bit
echo "ca6dee8faf0649479d18c4d758cfdd01c71750e3093726b51646948605090aa6  evaluation/maxcluster/maxcluster64bit" | shasum -a 256 -c -
docker build --platform linux/amd64 -t maxcluster -f evaluation/maxcluster.Dockerfile evaluation/maxcluster