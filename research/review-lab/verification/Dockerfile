FROM rust@sha256:df62ac7989cb1de3fe91497ed50fdb5148534baafcb75bdabef0a5f7b965f7a2
ENV HOME=/work CARGO_HOME=/work/cargo CARGO_TARGET_DIR=/work/build CARGO_BUILD_JOBS=4 CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
RUN mkdir /work && chown 1000:1000 /work
USER 1000:1000
WORKDIR /work
COPY --chown=1000:1000 before before
COPY --chown=1000:1000 after after
RUN set -eu; for dir in before after; do (cd "$dir"; cargo test --locked -p vepo-cli --bin vepo --no-run; for p in crates/*; do cargo clean -p "${p##*/}"; done); done
ENV CARGO_NET_OFFLINE=true
