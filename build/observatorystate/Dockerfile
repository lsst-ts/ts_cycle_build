ARG cycle
ARG hub

FROM ${hub}/deploy-env:${cycle}

LABEL maintainer="Sebastian Aranda <sebastian.aranda@noirlab.edu>"

WORKDIR /home/saluser/

ARG ts_observatorystate

RUN source /home/saluser/.setup_sal_env.sh && \
    mamba install -c lsstts \
    ts-observatorystate=${ts_observatorystate}

LABEL ts_observatorystate=${ts_observatorystate}

COPY startup.sh /home/saluser/.startup.sh 
USER root
RUN chown saluser:saluser /home/saluser/.startup.sh && \
    chmod a+x /home/saluser/.startup.sh
USER saluser
