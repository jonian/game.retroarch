#!/bin/bash

. /etc/os-release

# Raspbian moved Buster from archive.raspbian.org to legacy.raspbian.org
if [ "${VERSION_CODENAME}" = "buster" ]; then
  sed -i 's|archive.raspbian.org|legacy.raspbian.org|g' /etc/apt/sources.list /etc/apt/sources.list.d/*.list
fi

# Debian moved Bullseye from deb.debian.org to archive.debian.org
if [ "${VERSION_CODENAME}" = "bullseye" ]; then
  sed -i 's|deb.debian.org|archive.debian.org|g' /etc/apt/sources.list /etc/apt/sources.list.d/*.list
fi

# Add the Deb-Multimedia repository to get FFmpeg 6 on Debian Bookworm
if [ "${VERSION_CODENAME}" = "bookworm" ]; then
  echo "deb https://www.deb-multimedia.org ${VERSION_CODENAME} main" \
    > /etc/apt/sources.list.d/deb-multimedia.list

  apt-get update -oAcquire::AllowInsecureRepositories=true
  apt-get install --allow-unauthenticated -yq deb-multimedia-keyring
fi
