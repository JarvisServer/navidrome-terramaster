FROM ubuntu:22.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 curl ffmpeg systemd nginx bzip2 ca-certificates && rm -rf /var/lib/apt/lists/*
RUN useradd --system --no-create-home --shell /usr/sbin/nologin hermes-navidrome
COPY qa/run.sh /qa/run.sh
RUN chmod 755 /qa/run.sh
ENTRYPOINT ["/bin/bash", "/qa/run.sh"]
